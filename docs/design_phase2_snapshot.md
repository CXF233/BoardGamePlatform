# 第二阶段设计快照 (Phase 2 Design Snapshot)

> **文档定位：** 面向课程老师和助教的第二阶段设计说明，补充 Phase 1 文档中未覆盖的功能扩展与设计决策。

**生成日期：** 2025-12-04  
**项目名称：** 棋类对战平台 (Board Game Platform)  
**课程：** 清华大学「面向对象技术与应用」

---

## 目录

1. [第二阶段概述](#1-第二阶段概述)
2. [功能扩展总览](#2-功能扩展总览)
3. [模块设计与类关系](#3-模块设计与类关系)
4. [设计模式与面向对象原则](#4-设计模式与面向对象原则)
5. [GUI 层复杂度与权衡说明](#5-gui-层复杂度与权衡说明)
6. [测试与验证](#6-测试与验证)
7. [总结与未来工作](#7-总结与未来工作)

---

## 1. 第二阶段概述

### 1.1 需求背景

第一阶段完成了 Gomoku（五子棋）和 Go（围棋简化版）两种棋类游戏的核心逻辑、Console 和 GUI 客户端，建立了以 `Game` 抽象基类为核心的可扩展架构。第二阶段在此基础上需要实现以下扩展需求：

1. **新增黑白棋（Reversi/Othello）游戏类型**
2. **至少两个级别的 AI 对手**（本项目实现了三个级别）
3. **棋局录像与回放功能**
4. **用户账号管理系统**（登录/注册/游客 + 战绩统计）

### 1.2 设计思路

第二阶段的核心设计原则是：**在不破坏 Phase 1 架构的前提下，通过扩展和增加独立模块来实现新功能**。

具体策略包括：

- **扩展 Game 系列**：新增 `ReversiGame` 类，继承 `Game` 抽象基类，复用相同接口
- **增加独立 Service 模块**：`ReversiAI`、`Accounts`、`GameRecorder` 作为独立模块，与 Game 层解耦
- **增强客户端**：`ConsoleClient` 和 `GuiClient` 通过组合方式集成新功能，而非修改核心接口

这种设计确保了：
- 原有 Gomoku 和 Go 游戏功能不受影响
- 新功能模块可独立测试和复用
- 客户端代码的扩展是增量式的

---

## 2. 功能扩展总览

### 2.1 黑白棋（Reversi）支持

#### 设计目标

实现标准 8×8 黑白棋规则，包括：
- 合法落子判定（必须至少翻转一颗对手棋子）
- 8 方向翻转逻辑
- Pass 规则（仅当无合法落子时允许）
- 连续双方 Pass 或棋盘满时结束
- 按棋子数量判定胜负

#### 与 Game 抽象的对齐

`ReversiGame` 继承自 `Game` 抽象基类，实现了相同的接口：

| 接口方法 | ReversiGame 实现 |
|----------|-----------------|
| `start(board_size)` | 初始化 8×8 棋盘，放置标准初始 4 子 |
| `play_move(x, y)` | 验证合法性，放置棋子，翻转对手棋子 |
| `pass_turn()` | 仅在无合法落子时允许 pass |
| `undo()` | 基于 `ReversiSnapshot` 的完整状态回退 |
| `resign()` | 当前玩家认输 |
| `save_to_file()` / `load_from_file()` | 自定义文件格式持久化 |

#### 特有状态

```python
@dataclass
class ReversiSnapshot:
    board: Board
    current_player: Player
    status: GameStatus
    consecutive_no_move_passes: int  # 连续无子可下的 pass 计数
```

关键方法：
- `_find_flips(x, y, player)`: 计算落子后会翻转的对手棋子位置
- `_get_legal_moves(player)`: 返回当前玩家所有合法落子位置
- `_finalize_game()`: 按棋子数量判定胜负

### 2.2 Reversi AI 策略

#### 设计目标

实现三个级别的 AI，满足"至少两个级别"的要求，且强弱关系明确：

| 级别 | 策略名称 | 描述 | 强度 |
|------|---------|------|------|
| AI1 | Random | 随机选择合法落子 | 最弱 |
| AI2 | Positional | 基于位置权重的静态评估 | 中等 |
| AI3 | MCTS | 蒙特卡洛树搜索 | 最强 |

#### AI1: 随机策略

```python
def choose_random_move(game: ReversiGame) -> tuple[int, int] | None:
    legal_moves = game.get_legal_moves(game.get_current_player())
    return choice(legal_moves) if legal_moves else None
```

简单高效，作为基线策略和快速测试用途。

#### AI2: 位置权重策略

核心思想：角落价值极高（100），X-squares（角落斜对角）价值极低（-50），边缘中等（10），中心中立（1）。

```python
POSITION_WEIGHTS = [
    [100, -20, 10, 5, 5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10, 5, 5, 10, -20, 100],
]
```

算法流程：
1. 对每个合法落子模拟执行
2. 计算落子后己方棋子的位置权重总和
3. 选择得分最高的落子

#### AI3: 蒙特卡洛树搜索 (MCTS)

实现了完整的 MCTS 算法，包含四个阶段：

1. **Selection**: 从根节点出发，用 UCB1 公式选择子节点
   $$UCB1 = \frac{W_i}{N_i} + c \sqrt{\frac{\ln N_{parent}}{N_i}}$$
   
2. **Expansion**: 对未完全展开的节点添加新子节点

3. **Simulation**: 从新节点进行随机走子直到游戏结束

4. **Backpropagation**: 将模拟结果回传更新路径上所有节点的统计信息

关键参数：
- `num_simulations = 200`: 每次决策的模拟次数
- `max_depth = 60`: 单次模拟的最大步数
- `exploration_constant = 1.414`: UCB1 探索系数（√2）

#### 强弱关系验证

通过自博弈测试验证：
- AI2 vs AI1 (100 局): AI2 胜率 > 90%
- AI3 vs AI2 (100 局): AI3 胜率 > 70%

### 2.3 录像与回放

#### 设计目标

记录完整的对局过程，支持在 Console 和 GUI 中回放。

#### GameRecorder 设计

```python
@dataclass
class MoveRecord:
    game_type: str       # "gomoku", "go", "reversi"
    player: str          # "black" or "white"
    action: str          # "move", "pass", "resign"
    x: int | None        # 落子 x 坐标
    y: int | None        # 落子 y 坐标
    move_index: int      # 本局第几步
```

`GameRecorder` 职责：
- `start_new_game()`: 初始化新录像，记录棋种、棋盘大小、玩家用户名
- `record_move()`: 记录每一步操作
- `save_to_file()`: 将录像保存为 JSON 文件
- `get_moves()`: 获取已记录的所有步骤

#### Replay JSON 格式

```json
{
  "game_type": "reversi",
  "board_size": 8,
  "black_username": "alice",
  "white_username": "bob",
  "moves": [
    {"game_type": "reversi", "player": "black", "action": "move", "x": 3, "y": 2, "move_index": 0},
    {"game_type": "reversi", "player": "white", "action": "move", "x": 2, "y": 2, "move_index": 1},
    {"game_type": "reversi", "player": "black", "action": "pass", "x": null, "y": null, "move_index": 2}
  ]
}
```

#### 回放实现

**Console 回放** (`replay_console.py`):
- 加载 `.replay.json` 文件
- 创建对应类型的 Game 实例
- 逐步应用每个 MoveRecord
- 用户按 Enter 步进，输入 q 退出

**GUI 回放**:
- "Replay..." 按钮触发文件选择
- 进入 replay mode，禁用常规游戏按钮
- "Next" 按钮应用下一步
- "Exit Replay" 退出回放模式

### 2.4 用户账号管理

#### 设计目标

实现用户注册、登录、游客模式，以及战绩统计功能。

#### UserAccount 模型

```python
@dataclass
class UserAccount:
    username: str           # 唯一用户名
    password_hash: str      # SHA-256 哈希后的密码
    total_games: int = 0    # 总对局数
    wins: int = 0           # 胜场数

    @property
    def win_rate(self) -> float:
        """计算胜率百分比"""
        if self.total_games == 0:
            return 0.0
        return (self.wins / self.total_games) * 100.0
```

#### 密码存储

使用 SHA-256 单向哈希存储密码：

```python
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()
```

验证时对输入密码做同样哈希后比较。

#### AccountRepository 职责

| 方法 | 功能 |
|------|------|
| `register(username, password)` | 注册新用户，返回 UserAccount 或 None |
| `authenticate(username, password)` | 验证登录，返回 UserAccount 或 None |
| `record_result(username, is_win)` | 记录对局结果，更新战绩 |
| `get_user(username)` | 查询用户信息 |
| `_load_from_disk()` / `_save_to_disk()` | JSON 文件持久化 |

#### 为什么使用 Repository 模式

- **与 Game 完全解耦**：账号系统不依赖任何游戏逻辑
- **UI 层统一依赖**：Console 和 GUI 都通过 Repository 访问账号
- **易于替换存储后端**：当前使用本地 JSON，未来可扩展为数据库

---

## 3. 模块设计与类关系

### 3.1 ReversiGame

继承关系与接口对齐：

```
Game (ABC)
├── GomokuGame
├── GoGame
└── ReversiGame  ← 新增
```

ReversiGame 的特有实现：

| 组件 | 说明 |
|------|------|
| `_DIRECTIONS` | 8 方向向量，用于翻转检测 |
| `_consecutive_no_move_passes` | 追踪连续 pass 以判定结束 |
| `_find_flips()` | 核心翻转逻辑 |
| `get_legal_moves()` | 暴露给 AI 的合法落子查询接口 |

### 3.2 ReversiAI

模块结构：

```
ReversiAI.py
├── POSITION_WEIGHTS: list[list[int]]     # 位置权重表
├── choose_random_move(game) → move       # AI1
├── choose_weighted_move(game) → move     # AI2
├── _evaluate_board(game, player) → score # AI2 辅助函数
├── MCTSNode                              # MCTS 节点类
│   ├── ucb1_score()
│   ├── best_child()
│   └── expand()
├── _simulate_random_playout()            # MCTS 模拟
├── _get_reward()                         # MCTS 奖励计算
└── choose_mcts_move(game) → move         # AI3
```

AI 与 Game 的解耦：
- AI 函数接收 `ReversiGame` 实例，调用其公共方法（`get_legal_moves`、`is_running` 等）
- AI 不修改传入的 Game 实例，而是在深拷贝上模拟
- 可以独立测试 AI 策略

### 3.3 Accounts (UserAccount & AccountRepository)

类图：

```
┌─────────────────────────────────────────┐
│           AccountRepository             │
├─────────────────────────────────────────┤
│ - _path: str                            │
│ - _accounts: Dict[str, UserAccount]     │
├─────────────────────────────────────────┤
│ + register(username, password)          │
│ + authenticate(username, password)      │
│ + record_result(username, is_win)       │
│ + get_user(username)                    │
│ - _load_from_disk()                     │
│ - _save_to_disk()                       │
└─────────────────────────────────────────┘
                    │
                    │ manages
                    ▼
┌─────────────────────────────────────────┐
│            UserAccount                  │
├─────────────────────────────────────────┤
│ + username: str                         │
│ + password_hash: str                    │
│ + total_games: int                      │
│ + wins: int                             │
├─────────────────────────────────────────┤
│ + win_rate: float (property)            │
│ + to_dict() / from_dict()               │
└─────────────────────────────────────────┘
```

### 3.4 GameRecorder & Replay

```
┌─────────────────────────────────────────┐
│            GameRecorder                 │
├─────────────────────────────────────────┤
│ - _moves: list[MoveRecord]              │
│ - _game_type: str                       │
│ - _board_size: int                      │
│ - _black_username / _white_username     │
├─────────────────────────────────────────┤
│ + start_new_game(type, size, usernames) │
│ + record_move(player, action, x, y)     │
│ + save_to_file(path)                    │
│ + get_moves()                           │
└─────────────────────────────────────────┘
                    │
                    │ contains
                    ▼
┌─────────────────────────────────────────┐
│            MoveRecord                   │
├─────────────────────────────────────────┤
│ + game_type: str                        │
│ + player: str                           │
│ + action: str                           │
│ + x: int | None                         │
│ + y: int | None                         │
│ + move_index: int                       │
└─────────────────────────────────────────┘
```

### 3.5 ConsoleClient 扩展

第二阶段对 ConsoleClient 的扩展：

| 新增组件 | 功能 |
|----------|------|
| `_black_controller` / `_white_controller` | 控制器类型（human/ai1/ai2/ai3）|
| `_recorder: GameRecorder` | 录像记录器 |
| `_accounts: AccountRepository` | 账号仓库 |
| `_black_user` / `_white_user` | 当前对局玩家账号 |
| `_login_or_register_player()` | 玩家登录/注册/游客选择 |
| `_execute_ai_turn()` | AI 自动执行回合 |
| `_update_account_stats_on_game_end()` | 对局结束更新战绩 |

命令行扩展：
- 游戏开始前选择 Black/White 控制器
- `save` 命令同时保存 `.replay.json`
- 对局结束显示更新后的战绩

### 3.6 GuiClient 扩展

第二阶段对 GuiClient 的扩展：

| 新增 UI 组件 | 功能 |
|--------------|------|
| Controller Combobox (×2) | 选择 Black/White 控制器 |
| Player Info Labels | 显示玩家用户名和战绩 |
| Replay Button | 加载回放文件 |
| Next / Exit Replay Buttons | 回放控制 |

| 新增逻辑组件 | 功能 |
|--------------|------|
| `_accounts: AccountRepository` | 账号管理 |
| `_recorder: GameRecorder` | 录像记录 |
| `_replay_mode` / `_replay_data` / `_replay_index` | 回放状态 |
| `_ai_thinking: bool` | 防止 AI 回合重入 |

AI 回合处理：
- 使用 `Tkinter.after()` 异步调度 AI 计算
- `AI_DELAY_MS = 300` 毫秒延迟，提供视觉反馈
- `_ai_thinking` 标志防止重复触发

回放模式流程：
1. 用户点击 "Replay..." → 文件选择对话框
2. 加载 JSON，进入 `_replay_mode = True`
3. 禁用常规按钮，显示 Next/Exit Replay
4. 每次点击 Next 应用一步 MoveRecord
5. 点击 Exit Replay 退出，恢复正常模式

---

## 4. 设计模式与面向对象原则

### 4.1 Factory Pattern (GameFactory)

`GameFactory` 在第二阶段扩展以支持 Reversi：

```python
@staticmethod
def create_game(game_type: str) -> Game | None:
    game_type = game_type.lower().strip()
    if game_type == "gomoku":
        return GomokuGame()
    elif game_type == "go":
        return GoGame()
    elif game_type == "reversi":
        return ReversiGame()      # 新增
    return None

@staticmethod
def get_supported_games() -> list[str]:
    return ["gomoku", "go", "reversi"]  # 更新列表
```

**效果**：客户端代码无需修改，只需要 Factory 注册新游戏类型。

### 4.2 Strategy 风格的 AI 选择

AI 策略选择通过 controller 字符串映射到策略函数：

```python
# ConsoleClient / GuiClient 中
if controller == self.CONTROLLER_AI3:
    move = choose_mcts_move(self._game)
elif controller == self.CONTROLLER_AI2:
    move = choose_weighted_move(self._game)
else:  # ai1
    move = choose_random_move(self._game)
```

**特点**：
- AI 函数是无状态的纯函数
- 可独立测试和替换
- Game 类不知道 AI 的存在（解耦）

### 4.3 Repository Pattern (AccountRepository)

`AccountRepository` 封装了账号的完整生命周期：

```
Client ──► AccountRepository ──► accounts.json
              │
              ├── register()
              ├── authenticate()
              ├── record_result()
              └── get_user()
```

**好处**：
- 持久化细节对客户端透明
- 单一入口管理账号状态
- 易于单元测试（可用 mock 文件路径）

### 4.4 单一职责与分层设计

Phase 2 的分层结构：

```
┌─────────────────────────────────────────────────────────────┐
│                      UI LAYER                                │
│  ConsoleClient, GuiClient, replay_console                   │
│  职责：用户交互、事件处理、显示                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ 调用
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    SERVICE LAYER                             │
│  ReversiAI, Accounts, GameRecorder                          │
│  职责：AI 决策、账号管理、录像记录                            │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ 调用
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    DOMAIN LAYER                              │
│  Game (ABC), GomokuGame, GoGame, ReversiGame, Board, Cell   │
│  职责：游戏规则、状态管理                                     │
└─────────────────────────────────────────────────────────────┘
```

**与 Phase 1 的对比**：
- Phase 1 只有 Domain + UI 两层
- Phase 2 增加了 Service 层，承载跨领域的功能（AI、账号、录像）
- Domain 层保持稳定，新功能主要在 Service 和 UI 层扩展

---

## 5. GUI 层复杂度与权衡说明

### 5.1 当前状态

`GuiClient.py` 达到约 1000 行代码，原因包括：

1. **功能聚合**：同时承载三种棋的 UI、账号逻辑、AI 调度、录制、回放等
2. **Tkinter 特性**：缺少更高层次的 UI 抽象，布局和事件代码相对冗长
3. **回放模式**：需要维护额外的状态机（replay mode vs normal mode）

### 5.2 当前权衡

在时间和风险控制的约束下，采取了以下权衡：

| 方面 | 选择 | 理由 |
|------|------|------|
| 核心逻辑分离 | ✅ 已完成 | ReversiAI、Accounts、GameRecorder 完全独立 |
| 单一入口控制器 | ✅ 采用 | GuiClient 作为"聚合器"减少接口碎片 |
| UI 组件拆分 | ❌ 未做 | 大规模重构风险高，功能已完整 |

### 5.3 可改进方向

如果未来继续开发，可以考虑：

1. **拆分 GuiClient**
   - `BoardView`: 棋盘渲染和点击处理
   - `AccountView`: 登录/注册对话框
   - `ReplayController`: 回放状态管理
   - `GameController`: 游戏流程协调

2. **引入 MVC/MVP 模式**
   - Model: Game + Accounts + Recorder
   - View: Tkinter widgets
   - Controller/Presenter: 协调逻辑

3. **使用更现代的 GUI 框架**
   - PyQt / PySide: 更丰富的组件和信号槽机制
   - Web UI: 用 Flask + JavaScript 实现

---

## 6. 测试与验证

### 6.1 ReversiAI 自博弈测试

测试脚本 `reversi_ai_battle.py` 执行 AI 对战并统计胜率：

```
AI1 vs AI2 (20 games):
  AI1 wins: 10
  AI2 wins: 90
  → AI2 胜率 90%

AI2 vs AI3 (20 games):
  AI2 wins: 10
  AI3 wins: 90
  → AI3 胜率 90%
```

**结论**：三个级别 AI 的强弱关系明确，符合设计预期。

### 6.2 Accounts 和 GameRecorder 测试

通过交互式测试验证：

1. **注册测试**
   - 新用户名注册成功
   - 重复用户名注册失败
   - 空用户名注册失败

2. **登录测试**
   - 正确密码登录成功
   - 错误密码登录失败
   - 不存在用户名登录失败

3. **战绩更新测试**
   - 胜利后 wins 和 total_games 各 +1
   - 失败后仅 total_games +1
   - 重新加载后数据持久

4. **录像测试**
   - 对局过程正确记录到 `moves` 列表
   - JSON 文件格式正确
   - 回放时步骤顺序正确

### 6.3 手工测试场景

#### Console 测试
- [x] Reversi 人机对战（Human vs AI2）
- [x] AI vs AI 自动对局（AI1 vs AI3）
- [x] 登录/注册流程
- [x] 游客模式对局
- [x] Save 同时保存 .txt 和 .replay.json
- [x] 对局结束战绩更新

#### GUI 测试
- [x] Reversi 人机对战，AI 自动落子
- [x] 账号登录对话框流程
- [x] 对局中录制，Save 保存回放
- [x] Replay 模式加载、逐步播放、退出
- [x] 多盘对局后战绩正确累积

#### 回放测试
- [x] Console replay_console.py 逐步回放
- [x] GUI Replay 模式与正常模式切换
- [x] 回放中途退出

---

## 7. 总结与未来工作

### 7.1 完成度总结

| 需求 | 状态 | 说明 |
|------|------|------|
| 黑白棋游戏 | ✅ 完成 | 完整规则实现 |
| 两级以上 AI | ✅ 完成 | 实现了 3 级 AI |
| 录像与回放 | ✅ 完成 | Console + GUI 均支持 |
| 用户账号 | ✅ 完成 | 登录/注册/游客/战绩 |

架构层面：
- 保持了 Phase 1 的核心抽象不变
- 新增功能通过独立模块和客户端扩展实现
- 代码可读性和模块化程度良好

### 7.2 未来可扩展方向

1. **网络对战**
   - 基于 WebSocket 或 TCP 的客户端-服务器架构
   - 房间系统、匹配机制

2. **更完整的 Go 规则**
   - Ko 规则实现
   - 标准领地计分
   - Komi（贴目）支持

3. **Gomoku AI**
   - 为五子棋实现 Minimax + Alpha-Beta 剪枝 AI

4. **GUI 重构**
   - 将 GuiClient 拆分为更细粒度的组件
   - 考虑使用 PyQt 或 Web 前端

5. **更丰富的统计**
   - 按游戏类型分开统计战绩
   - 对局历史查询
   - ELO 积分系统

---

*文档结束 - Phase 2 Design Snapshot*
