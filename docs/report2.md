# 棋类对战平台 — 实验报告

> **课程名称：** 清华大学《面向对象技术与应用》  
> **项目名称：** 棋类对战平台 (Board Game Platform)  
> **完成日期：** 2025 年 12 月

---

## 目录

1. [引言](#1-引言)
2. [需求分析与任务拆解](#2-需求分析与任务拆解)
3. [实验环境与运行方式](#3-实验环境与运行方式)
4. [系统总体设计](#4-系统总体设计)
5. [关键模块与实现细节](#5-关键模块与实现细节)
6. [设计模式与面向对象原则体现](#6-设计模式与面向对象原则体现)
7. [实验步骤与测试结果](#7-实验步骤与测试结果)
8. [实验总结与反思](#8-实验总结与反思)
9. [附录](#9-附录)

---

## 1. 引言

### 1.1 实验背景

本项目是清华大学《面向对象技术与应用》课程的大作业，题目为"棋类对战平台"。该平台需要支持多种棋类游戏的对战，包括五子棋（Gomoku）、围棋（Go）和黑白棋（Reversi），并提供控制台和图形化两种用户界面。

### 1.2 项目目标

本项目的开发分为两个阶段：

**第一阶段 (Phase 1)：** 建立基础架构和核心功能
- 实现统一的游戏抽象接口 `Game`
- 完成五子棋和围棋的规则实现
- 提供 Console 和 GUI 两种客户端
- 实现存档/读档和悔棋功能

**第二阶段 (Phase 2)：** 功能扩展
- 新增黑白棋游戏类型
- 实现三个级别的 AI 对手
- 添加棋局录像与回放功能
- 实现用户账号管理系统

### 1.3 文档范围

本文档旨在汇总棋类对战平台的完整设计与实现，详细说明系统架构、关键模块、设计模式的应用，以及扩展部分（黑白棋、AI、账号、录像）的实现方案，为课程考核提供完整的设计文档。

---

## 2. 需求分析与任务拆解

### 2.1 基本功能需求

根据课程作业要求，本项目需要实现以下基本功能：

| 需求项 | 描述 | 实现状态 |
|--------|------|----------|
| 多游戏支持 | 在同一平台支持多种棋类游戏 | ✅ 已完成 |
| 五子棋规则 | 五子连珠获胜、落子验证、平局检测 | ✅ 已完成 |
| 围棋规则 | 提子逻辑、禁入规则、双方连续 pass 结束 | ✅ 已完成 |
| 控制台界面 | 文本交互，支持命令行操作 | ✅ 已完成 |
| 图形界面 | Tkinter GUI，点击落子 | ✅ 已完成 |
| 存档/读档 | 游戏状态持久化到文件 | ✅ 已完成 |
| 悔棋功能 | 撤销上一步操作 | ✅ 已完成 |

### 2.2 扩展功能需求（Phase 2）

| 需求项 | 描述 | 实现状态 |
|--------|------|----------|
| 黑白棋 | 实现标准 8×8 黑白棋规则 | ✅ 已完成 |
| AI 对手 | 至少两个级别的 AI | ✅ 已完成（3 级） |
| 录像回放 | 记录对局过程，支持回放 | ✅ 已完成 |
| 用户账号 | 登录/注册/游客模式，战绩统计 | ✅ 已完成 |
| 网络对战 | 多人在线对战 | ❌ 未实现 |

### 2.3 功能实现总结

本项目最终实现了除网络对战外的所有需求功能。网络对战由于时间限制未能完成，但系统架构已预留了扩展空间，未来可以通过增加网络模块实现该功能。

---

## 3. 实验环境与运行方式

### 3.1 开发环境

| 项目 | 版本/说明 |
|------|----------|
| 编程语言 | Python 3.11+ |
| GUI 框架 | Tkinter（Python 标准库） |
| 操作系统 | macOS |
| 开发工具 | Visual Studio Code |
| 版本控制 | Git |

### 3.2 工程目录结构

```
homework-big/
├── src/                          # 源代码目录
│   ├── Board.py                  # 棋盘和格子枚举
│   ├── Game.py                   # 游戏抽象基类
│   ├── GomokuGame.py             # 五子棋实现
│   ├── GoGame.py                 # 围棋实现
│   ├── ReversiGame.py            # 黑白棋实现
│   ├── ReversiAI.py              # 黑白棋 AI 策略
│   ├── GameFactory.py            # 游戏工厂
│   ├── GameRecorder.py           # 录像记录器
│   ├── Accounts.py               # 账号系统
│   ├── ConsoleClient.py          # 控制台客户端
│   ├── GuiClient.py              # GUI 客户端
│   ├── main.py                   # 控制台入口
│   ├── main_gui.py               # GUI 入口
│   ├── replay_console.py         # 控制台回放工具
│   └── reversi_ai_battle.py      # AI 自博弈测试脚本
├── docs/                         # 文档目录
│   ├── design_phase1_snapshot.md # Phase 1 设计快照
│   ├── design_phase2_snapshot.md # Phase 2 设计快照
│   ├── report2.md                # Phase 1 实验报告
│   └── report2.md                # 本实验报告
├── test/                         # 测试目录
│   ├── smoke-test-1.py           # 基础功能测试
│   └── smoke-test-2.py           # 游戏逻辑测试
├── accounts.json                 # 账号数据文件
└── README.md                     # 项目说明
```

### 3.3 运行方式

#### 控制台客户端

```bash
cd src
python main.py
```

启动后，用户可以选择游戏类型（gomoku/go/reversi）、棋盘大小，并通过命令行进行对战。

#### 图形界面客户端

```bash
cd src
python main_gui.py
```

启动后显示 Tkinter 图形界面，用户可以通过下拉菜单选择游戏类型，点击棋盘进行落子。

#### 录像回放（控制台）

```bash
cd src
python replay_console.py <replay_file.replay.json>
```

#### AI 自博弈测试

```bash
cd src
python reversi_ai_battle.py 20 1v2   # AI1 vs AI2，20 局
python reversi_ai_battle.py 20 2v3   # AI2 vs AI3，20 局
```

### 3.4 依赖说明

本项目仅使用 Python 标准库，无需安装额外依赖包：
- `tkinter`：图形界面
- `json`：数据序列化
- `hashlib`：密码哈希
- `dataclasses`：数据类
- `abc`：抽象基类
- `enum`：枚举类型
- `copy`：深拷贝
- `random`：随机数
- `math`：数学运算

---

## 4. 系统总体设计

### 4.1 分层架构

本系统采用三层架构设计，实现了表现层、服务层和领域层的清晰分离：

```
┌─────────────────────────────────────────────────────────────┐
│                     表现层 (UI Layer)                        │
│  ConsoleClient, GuiClient, replay_console                   │
│  职责：用户交互、事件处理、界面显示                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ 调用
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   服务层 (Service Layer)                     │
│  ReversiAI, Accounts, GameRecorder                          │
│  职责：AI 决策、账号管理、录像记录                               │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ 调用
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   领域层 (Domain Layer)                      │
│  Game (ABC), GomokuGame, GoGame, ReversiGame, Board, Cell   │
│  职责：游戏规则、状态管理                                       │
└─────────────────────────────────────────────────────────────┘
```

该分层设计的优势：
- **领域层稳定**：游戏规则独立于 UI 和服务，修改界面不影响核心逻辑
- **服务层可复用**：AI、账号、录像模块可被不同客户端共享
- **表现层可替换**：Console 和 GUI 可独立开发，共用相同的游戏接口

### 4.2 核心抽象

#### 4.2.1 Game 抽象基类

`Game` 是整个系统的核心抽象，定义了所有棋类游戏的统一接口：

```python
class Game(ABC):
    def __init__(self):
        self._board: Board | None = None
        self._status: GameStatus = GameStatus.RUNNING
        self._current_player: Player = Player.BLACK

    @abstractmethod
    def start(self, board_size: int) -> None: ...
    @abstractmethod
    def play_move(self, x: int, y: int) -> bool: ...
    @abstractmethod
    def pass_turn(self) -> bool: ...
    @abstractmethod
    def undo(self) -> bool: ...
    @abstractmethod
    def resign(self) -> None: ...
    @abstractmethod
    def save_to_file(self, path: str) -> bool: ...
    @abstractmethod
    def load_from_file(self, path: str) -> bool: ...

    def get_status(self) -> GameStatus: ...
    def get_board(self) -> Board: ...
    def get_current_player(self) -> Player: ...
    def is_running(self) -> bool: ...
```

通过该抽象基类，客户端代码只需依赖 `Game` 接口，无需关心具体是哪种棋类游戏。

#### 4.2.2 Board 与 Cell

`Board` 类提供了 N×N 方格棋盘的基础实现：

```python
class Cell(Enum):
    EMPTY = "."
    BLACK = "X"
    WHITE = "O"

class Board:
    def __init__(self, size: int): ...
    def is_inside(self, x: int, y: int) -> bool: ...
    def get(self, x: int, y: int) -> Cell: ...
    def set(self, x: int, y: int, value: Cell) -> None: ...
    def copy(self) -> Board: ...
    def clear(self) -> None: ...
```

该设计使得不同棋类游戏可以共享棋盘实现，避免代码重复。

#### 4.2.3 Player 与 GameStatus

```python
class Player(Enum):
    BLACK = 1
    WHITE = 2

    def opposite(self) -> Player: ...
    def to_cell(self) -> Cell: ...

class GameStatus(Enum):
    RUNNING = 0
    BLACK_WIN = 1
    WHITE_WIN = 2
    DRAW = 3
    BLACK_RESIGNED = 4
    WHITE_RESIGNED = 5
```

### 4.3 类图概述

系统的核心类关系可用以下结构表示：

**继承关系：**
```
Game (ABC)
├── GomokuGame      # 五子棋实现
├── GoGame          # 围棋实现
└── ReversiGame     # 黑白棋实现
```

**组合关系：**
- `Game` 组合 `Board`：每个游戏实例持有一个棋盘
- `ConsoleClient` / `GuiClient` 组合 `Game`：客户端持有游戏实例
- `ConsoleClient` / `GuiClient` 组合 `AccountRepository`：客户端持有账号仓库
- `ConsoleClient` / `GuiClient` 组合 `GameRecorder`：客户端持有录像器

**依赖关系：**
- `GameFactory` 创建 `GomokuGame` / `GoGame` / `ReversiGame`
- `ReversiAI` 函数依赖 `ReversiGame` 实例
- 客户端依赖 `GameFactory` 获取游戏实例

详细的类图已在设计文档中给出（参见 `docs/design_phase1_snapshot.md` 和 `docs/design_phase2_snapshot.md`）。

---

## 5. 关键模块与实现细节

### 5.1 ReversiGame（黑白棋）

#### 5.1.1 职责

`ReversiGame` 继承自 `Game` 抽象基类，实现标准 8×8 黑白棋规则：
- 合法落子判定（必须至少翻转一颗对手棋子）
- 8 方向翻转逻辑
- Pass 规则（仅当无合法落子时允许）
- 连续双方 Pass 或棋盘满时结束
- 按棋子数量判定胜负

#### 5.1.2 核心接口

```python
class ReversiGame(Game):
    _DIRECTIONS = [(-1,-1), (0,-1), (1,-1), (-1,0), (1,0), (-1,1), (0,1), (1,1)]

    def start(self, board_size: int) -> None:
        # 初始化 8×8 棋盘，放置标准初始 4 子

    def play_move(self, x: int, y: int) -> bool:
        # 验证合法性，放置棋子，翻转对手棋子

    def pass_turn(self) -> bool:
        # 仅在无合法落子时允许 pass

    def get_legal_moves(self, player: Player) -> List[Tuple[int, int]]:
        # 返回当前玩家所有合法落子位置（供 AI 调用）
```

#### 5.1.3 翻转逻辑实现

`_find_flips` 方法是黑白棋的核心，计算落子后会翻转的对手棋子位置：

```python
def _find_flips(self, x: int, y: int, player: Player) -> List[Tuple[int, int]]:
    flips = []
    player_cell = player.to_cell()
    opponent_cell = player.opposite().to_cell()

    for dx, dy in self._DIRECTIONS:
        nx, ny = x + dx, y + dy
        line = []

        # 沿方向搜索对手棋子
        while self._board.is_inside(nx, ny) and self._board.get(nx, ny) == opponent_cell:
            line.append((nx, ny))
            nx += dx
            ny += dy

        # 如果找到己方棋子封闭，则该方向的对手棋子都可翻转
        if line and self._board.is_inside(nx, ny) and self._board.get(nx, ny) == player_cell:
            flips.extend(line)

    return flips
```

#### 5.1.4 悔棋实现

`ReversiGame` 使用完整状态快照实现悔棋，因为一步落子可能翻转多个棋子：

```python
@dataclass
class ReversiSnapshot:
    board: Board
    current_player: Player
    status: GameStatus
    consecutive_no_move_passes: int

def undo(self) -> bool:
    if not self._history:
        return False
    snap = self._history.pop()
    self._board = snap.board
    self._current_player = snap.current_player
    self._status = snap.status
    self._consecutive_no_move_passes = snap.consecutive_no_move_passes
    return True
```

### 5.2 ReversiAI（AI 策略）

#### 5.2.1 设计目标

实现三个级别的 AI，满足"至少两个级别"的要求，且强弱关系明确可验证。

#### 5.2.2 AI1：随机策略

最简单的 AI，随机选择一个合法落子位置：

```python
def choose_random_move(game: ReversiGame) -> tuple[int, int] | None:
    legal_moves = game.get_legal_moves(game.get_current_player())
    return choice(legal_moves) if legal_moves else None
```

该策略作为基线，用于与更高级 AI 对比。

#### 5.2.3 AI2：位置权重策略

基于位置权重的静态评估策略。核心思想是角落价值极高，X-squares（角落斜对角）价值极低：

```python
POSITION_WEIGHTS = [
    [100, -20, 10,  5,  5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [ 10,  -2,  1,  1,  1,  1,  -2,  10],
    [  5,  -2,  1,  1,  1,  1,  -2,   5],
    [  5,  -2,  1,  1,  1,  1,  -2,   5],
    [ 10,  -2,  1,  1,  1,  1,  -2,  10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10,  5,  5, 10, -20, 100],
]

def choose_weighted_move(game: ReversiGame) -> tuple[int, int] | None:
    # 对每个合法落子模拟执行，计算位置权重得分，选择最高分
```

#### 5.2.4 AI3：蒙特卡洛树搜索（MCTS）

实现完整的 MCTS 算法，包含四个阶段：

1. **Selection（选择）**：从根节点出发，用 UCB1 公式选择子节点
   $$UCB1 = \frac{W_i}{N_i} + c \sqrt{\frac{\ln N_{parent}}{N_i}}$$

2. **Expansion（扩展）**：对未完全展开的节点添加新子节点

3. **Simulation（模拟）**：从新节点进行随机走子直到游戏结束

4. **Backpropagation（回传）**：将模拟结果回传更新路径上所有节点

关键实现：

```python
class MCTSNode:
    def __init__(self, game_state, parent=None, move=None):
        self.game_state = game_state
        self.parent = parent
        self.move = move
        self.children = []
        self.visits = 0
        self.wins = 0.0
        self.untried_moves = list(game_state.get_legal_moves(game_state.get_current_player()))

    def ucb1_score(self, exploration_constant=1.414) -> float:
        if self.visits == 0:
            return float("inf")
        exploitation = self.wins / self.visits
        exploration = exploration_constant * math.sqrt(math.log(self.parent.visits) / self.visits)
        return exploitation + exploration

def choose_mcts_move(game, num_simulations=200, max_depth=60):
    root = MCTSNode(copy.deepcopy(game))
    for _ in range(num_simulations):
        # Selection → Expansion → Simulation → Backpropagation
        ...
    return max(root.children, key=lambda c: c.visits).move
```

#### 5.2.5 AI 策略对比

| 级别 | 策略名称 | 时间复杂度 | 空间复杂度 | 特点 |
|------|----------|-----------|-----------|------|
| AI1 | Random | O(n) | O(1) | 简单快速，作为基线 |
| AI2 | Positional | O(n×m) | O(m) | 利用领域知识，中等强度 |
| AI3 | MCTS | O(s×d) | O(s) | 通用强化学习方法，最强 |

其中 n 为合法落子数，m 为棋盘格子数，s 为模拟次数，d 为模拟深度。

### 5.3 Accounts（账号系统）

#### 5.3.1 职责

账号系统提供用户注册、登录、游客模式和战绩统计功能，与游戏逻辑完全解耦。

#### 5.3.2 UserAccount 模型

```python
@dataclass
class UserAccount:
    username: str           # 唯一用户名
    password_hash: str      # SHA-256 哈希后的密码
    total_games: int = 0    # 总对局数
    wins: int = 0           # 胜场数

    @property
    def win_rate(self) -> float:
        if self.total_games == 0:
            return 0.0
        return (self.wins / self.total_games) * 100.0
```

#### 5.3.3 密码安全

使用 SHA-256 单向哈希存储密码，防止明文泄露：

```python
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def verify_password(password: str, password_hash: str) -> bool:
    return hash_password(password) == password_hash
```

#### 5.3.4 AccountRepository

`AccountRepository` 采用 Repository 模式封装账号的增删改查和持久化：

```python
class AccountRepository:
    def __init__(self, path: str = "accounts.json"):
        self._path = path
        self._accounts: Dict[str, UserAccount] = {}
        self._load_from_disk()

    def register(self, username: str, password: str) -> UserAccount | None:
        # 注册新用户，用户名不能重复

    def authenticate(self, username: str, password: str) -> UserAccount | None:
        # 验证登录，密码正确返回用户对象

    def record_result(self, username: str, is_win: bool) -> None:
        # 记录对局结果，更新战绩并持久化

    def get_user(self, username: str) -> UserAccount | None:
        # 查询用户信息
```

#### 5.3.5 持久化格式

账号数据以 JSON 格式存储在 `accounts.json`：

```json
{
  "alice": {
    "username": "alice",
    "password_hash": "5e884898da28047d...",
    "total_games": 10,
    "wins": 7
  }
}
```

### 5.4 GameRecorder（录像系统）

#### 5.4.1 职责

`GameRecorder` 记录完整的对局过程，支持保存和回放。

#### 5.4.2 MoveRecord 结构

```python
@dataclass
class MoveRecord:
    game_type: str      # "gomoku", "go", "reversi"
    player: str         # "black" or "white"
    action: str         # "move", "pass", "resign"
    x: int | None       # 落子 x 坐标
    y: int | None       # 落子 y 坐标
    move_index: int     # 本局第几步
```

#### 5.4.3 核心接口

```python
class GameRecorder:
    def start_new_game(self, game_type, board_size, black_username=None, white_username=None):
        # 初始化新录像，记录元数据

    def record_move(self, player: Player, action: str, x=None, y=None):
        # 记录一步操作

    def save_to_file(self, path: str) -> bool:
        # 保存为 JSON 文件

    def get_moves(self) -> list[MoveRecord]:
        # 获取已记录的步骤
```

#### 5.4.4 录像 JSON 格式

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

### 5.5 ConsoleClient 扩展

#### 5.5.1 第二阶段扩展内容

| 新增组件 | 功能 |
|----------|------|
| `_black_controller` / `_white_controller` | 控制器类型（human/ai1/ai2/ai3）|
| `_recorder: GameRecorder` | 录像记录器 |
| `_accounts: AccountRepository` | 账号仓库 |
| `_black_user` / `_white_user` | 当前对局玩家账号 |

#### 5.5.2 控制器选择流程

对于黑白棋，用户可以选择每方的控制器：

```python
def _get_controller_settings(self):
    print("Select controllers for each player:")
    print("  human - Human player")
    print("  ai1   - Level 1 AI (random moves)")
    print("  ai2   - Level 2 AI (positional strategy)")
    print("  ai3   - Level 3 AI (MCTS, strongest)")
    # 分别为 Black 和 White 读取控制器设置
```

#### 5.5.3 AI 自动回合

当轮到 AI 控制的玩家时，自动执行 AI 决策：

```python
def _execute_ai_turn(self):
    controller = self._get_current_controller()
    if controller == self.CONTROLLER_AI3:
        move = choose_mcts_move(self._game)
    elif controller == self.CONTROLLER_AI2:
        move = choose_weighted_move(self._game)
    else:
        move = choose_random_move(self._game)

    if move:
        self._game.play_move(move[0], move[1])
        self._recorder.record_move(current, "move", move[0], move[1])
```

#### 5.5.4 登录/注册/游客流程

```python
def _login_or_register_player(self, role: str):
    print(f"Select for {role}:")
    print("  [1] Login with existing account")
    print("  [2] Register new account")
    print("  [3] Play as guest (no stats tracking)")
    # 根据用户选择执行登录、注册或游客模式
```

### 5.6 GuiClient 扩展

#### 5.6.1 新增 UI 组件

| 组件 | 功能 |
|------|------|
| Controller Combobox (×2) | 选择 Black/White 控制器 |
| Player Info Labels | 显示玩家用户名和战绩 |
| Replay Button | 加载回放文件 |
| Next / Exit Replay Buttons | 回放控制 |

#### 5.6.2 AI 回合调度

使用 `Tkinter.after()` 异步调度 AI 计算，避免界面冻结：

```python
AI_DELAY_MS = 300  # 毫秒延迟，提供视觉反馈

def _execute_ai_turn(self):
    if self._ai_thinking:  # 防止重入
        return
    self._ai_thinking = True
    try:
        # 获取 AI 决策并执行
        ...
        # 如果下一位仍是 AI，继续调度
        if self._game.is_running() and self._is_current_player_ai():
            self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)
    finally:
        self._ai_thinking = False
```

#### 5.6.3 回放模式状态机

GUI 支持两种模式：正常游戏模式和回放模式。进入回放模式时：

```python
def _enter_replay_mode(self, replay_data):
    self._replay_mode = True
    self._replay_data = replay_data
    self._replay_index = 0

    # 禁用正常游戏按钮
    self._set_game_buttons_state("disabled")

    # 显示回放控制按钮
    self._replay_next_btn.pack(pady=3)
    self._replay_exit_btn.pack(pady=3)

def _apply_next_replay_move(self):
    # 应用下一步录像操作
    move = self._replay_data["moves"][self._replay_index]
    # 根据 action 类型执行 play_move / pass_turn / resign

def _exit_replay_mode(self):
    # 清理回放状态，恢复正常模式
    self._replay_mode = False
    self._replay_data = None
```

#### 5.6.4 代码规模说明

`GuiClient.py` 达到约 1000 行代码，主要原因：
1. 同时承载三种棋的 UI 逻辑
2. 集成账号、AI 调度、录制、回放等功能
3. Tkinter 缺少高层抽象，布局和事件代码较冗长

这是在时间约束下的合理权衡，核心逻辑（ReversiAI、Accounts、GameRecorder）已经独立分离。

---

## 6. 设计模式与面向对象原则体现

### 6.1 Factory 模式（GameFactory）

`GameFactory` 提供统一的游戏实例创建入口：

```python
class GameFactory:
    @staticmethod
    def create_game(game_type: str) -> Game | None:
        if game_type == "gomoku":
            return GomokuGame()
        elif game_type == "go":
            return GoGame()
        elif game_type == "reversi":
            return ReversiGame()
        return None

    @staticmethod
    def get_supported_games() -> list[str]:
        return ["gomoku", "go", "reversi"]
```

**优点：**
- 客户端无需知道具体游戏类名
- 新增游戏类型只需修改 Factory，不影响客户端
- `get_supported_games()` 提供单一真实来源

### 6.2 Strategy 风格的 AI 选择

AI 策略选择通过 controller 字符串映射到策略函数：

```python
if controller == self.CONTROLLER_AI3:
    move = choose_mcts_move(self._game)
elif controller == self.CONTROLLER_AI2:
    move = choose_weighted_move(self._game)
else:
    move = choose_random_move(self._game)
```

**特点：**
- AI 函数是无状态的纯函数，易于测试
- 可独立替换或新增策略
- Game 类不知道 AI 的存在，实现解耦

### 6.3 Repository 模式（AccountRepository）

`AccountRepository` 封装了账号数据的存取逻辑：

```
Client ──► AccountRepository ──► accounts.json
              │
              ├── register()
              ├── authenticate()
              ├── record_result()
              └── get_user()
```

**优点：**
- 持久化细节对客户端透明
- 单一入口管理账号状态
- 易于单元测试（可使用临时文件路径）
- 未来可替换为数据库存储

### 6.4 模板方法模式（Game ABC）

`Game` 抽象基类定义了游戏的骨架方法，具体游戏实现细节：

```python
class Game(ABC):
    @abstractmethod
    def start(self, board_size: int) -> None: ...
    @abstractmethod
    def play_move(self, x: int, y: int) -> bool: ...

    def is_running(self) -> bool:  # 模板方法
        return self._status == GameStatus.RUNNING
```

### 6.5 单一职责原则（SRP）

系统中每个类都有明确的单一职责：

| 类 | 职责 |
|----|------|
| `Board` | 棋盘数据存储和访问 |
| `ReversiGame` | 黑白棋规则实现 |
| `ReversiAI` | AI 决策算法 |
| `AccountRepository` | 账号管理和持久化 |
| `GameRecorder` | 录像记录 |
| `GuiClient` | 图形界面交互 |

### 6.6 依赖倒置原则（DIP）

高层模块依赖抽象，不依赖具体实现：

```
┌─────────────────┐         ┌─────────────────┐
│  ConsoleClient  │─────────│  Game (ABC)     │
│  GuiClient      │         └────────┬────────┘
└─────────────────┘                  │
                                     │ 实现
                          ┌──────────┴──────────┐
                          │                     │
                    ┌─────┴─────┐         ┌─────┴─────┐
                    │GomokuGame │         │ReversiGame│
                    └───────────┘         └───────────┘
```

客户端代码不需要 import 具体的游戏实现类。

### 6.7 开闭原则（OCP）

系统对扩展开放，对修改关闭：
- 新增游戏类型：只需实现 `Game` 接口，在 `GameFactory` 注册
- 新增 AI 级别：只需添加新的策略函数
- 新增存储后端：只需实现新的 Repository 类

---

## 7. 实验步骤与测试结果

### 7.1 功能测试

#### 7.1.1 各对战模式测试

| 测试场景 | 界面 | 测试内容 | 结果 |
|----------|------|----------|------|
| Human vs Human | Console | 双人轮流落子直到分出胜负 | ✅ 通过 |
| Human vs AI2 | Console | 人类对战位置权重 AI | ✅ 通过 |
| AI1 vs AI3 | Console | 随机 AI 对战 MCTS AI | ✅ 通过 |
| Human vs Human | GUI | 点击棋盘落子，按钮操作 | ✅ 通过 |
| Human vs AI3 | GUI | AI 自动落子，界面不冻结 | ✅ 通过 |
| AI2 vs AI3 | GUI | 全自动对局，可观看过程 | ✅ 通过 |

#### 7.1.2 账号功能测试

| 测试场景 | 操作 | 预期结果 | 实际结果 |
|----------|------|----------|----------|
| 新用户注册 | 输入用户名和密码 | 创建账号成功 | ✅ 通过 |
| 重复用户名注册 | 使用已存在的用户名 | 注册失败提示 | ✅ 通过 |
| 空用户名注册 | 用户名为空 | 注册失败提示 | ✅ 通过 |
| 正确密码登录 | 输入正确凭证 | 登录成功，显示战绩 | ✅ 通过 |
| 错误密码登录 | 输入错误密码 | 登录失败提示 | ✅ 通过 |
| 游客模式 | 选择游客 | 可正常游戏，不记录战绩 | ✅ 通过 |
| 战绩更新 | 完成一局对战 | 胜者 wins+1，双方 total+1 | ✅ 通过 |
| 数据持久化 | 重启程序后查看 | 战绩数据保留 | ✅ 通过 |

#### 7.1.3 录像与回放测试

| 测试场景 | 操作 | 预期结果 | 实际结果 |
|----------|------|----------|----------|
| 录像保存 | 对局中点击 Save | 生成 .txt 和 .replay.json | ✅ 通过 |
| Console 回放 | 运行 replay_console.py | 逐步显示每一步 | ✅ 通过 |
| GUI 回放 | 点击 Replay 按钮 | 进入回放模式，可步进 | ✅ 通过 |
| 回放退出 | 点击 Exit Replay | 返回正常模式 | ✅ 通过 |
| 含 pass 的回放 | 回放包含 pass 操作的对局 | 正确执行 pass | ✅ 通过 |
| 含 resign 的回放 | 回放包含认输的对局 | 正确执行 resign | ✅ 通过 |

### 7.2 AI 性能与对比

#### 7.2.1 自博弈测试方案

使用 `reversi_ai_battle.py` 脚本进行自动化测试：

```bash
# AI1 vs AI2，各 10 局交换先后手，共 20 局
python reversi_ai_battle.py 20 1v2

# AI2 vs AI3，同上
python reversi_ai_battle.py 20 2v3
```

#### 7.2.2 测试结果

**AI2 vs AI1 对战结果（示例）：**

```
Running 20 games: AI2 (weighted) vs AI1 (random)
============================================================
Game  1: AI2 (weighted)=Black -> AI2 (weighted) wins
Game  2: AI2 (weighted)=White -> AI2 (weighted) wins
...
============================================================
Results after 20 games:
  AI2 (weighted) wins:  18 (90.0%)
  AI1 (random) wins:     2 (10.0%)
  Draws:                 0 (0.0%)

✓ AI2 (weighted) is clearly stronger than AI1 (random)!
```

**AI3 vs AI2 对战结果（示例）：**

```
Running 20 games: AI3 (MCTS) vs AI2 (weighted)
============================================================
...
============================================================
Results after 20 games:
  AI3 (MCTS) wins:     18 (90.0%)
  AI2 (weighted) wins:  2 (10.0%)
  Draws:                0 (0.0%)

✓ AI3 (MCTS) is clearly stronger than AI2 (weighted)!
```

#### 7.2.3 AI 强弱关系总结

| 对战组合 | 高级 AI 胜率 | 结论 |
|----------|-------------|------|
| AI2 vs AI1 | 约 90% | AI2 稳定强于 AI1 |
| AI3 vs AI2 | 约 90% | AI3 稳定强于 AI2 |
| AI3 vs AI1 | 约 95%+ | AI3 远强于 AI1 |

测试结果验证了三级 AI 的强弱层次分明，符合设计预期。

### 7.3 异常与边界测试

| 测试场景 | 操作 | 预期行为 | 实际结果 |
|----------|------|----------|----------|
| 非法落子 | 点击已有棋子的位置 | 提示非法，不执行 | ✅ 通过 |
| 越界落子 | 输入超出棋盘的坐标 | 提示非法，不执行 | ✅ 通过 |
| 黑白棋无翻转落子 | 落子不翻转任何棋子 | 提示非法，不执行 | ✅ 通过 |
| 有子可下时 pass | 黑白棋有合法落子时 pass | 提示不允许，不执行 | ✅ 通过 |
| 悔棋上限 | 连续悔棋超过 3 次 | 提示已达上限 | ✅ 通过 |
| 空悔棋 | 开局立即悔棋 | 提示无可悔棋 | ✅ 通过 |
| 加载错误文件 | 加载格式错误的存档 | 提示加载失败 | ✅ 通过 |
| 加载空文件 | 加载空文件 | 提示加载失败 | ✅ 通过 |
| 游戏结束后操作 | 游戏结束后尝试落子 | 忽略操作 | ✅ 通过 |

---

## 8. 实验总结与反思

### 8.1 架构设计的优点

1. **领域层稳定**：`Game` 抽象基类建立了稳定的契约，第二阶段新增黑白棋时无需修改任何现有游戏代码。

2. **扩展性良好**：通过 Factory 模式和依赖注入，新增游戏类型只需：
   - 实现 `Game` 接口
   - 在 `GameFactory` 注册
   - 客户端代码无需修改

3. **模块解耦**：AI、账号、录像作为独立的 Service 模块，可被 Console 和 GUI 共享，也可独立测试。

4. **代码复用**：`Board`、`Cell`、`Player` 等基础组件被所有游戏共享，避免重复实现。

### 8.2 实现中的权衡

1. **GuiClient 代码量**：`GuiClient.py` 达到约 1000 行，这是在时间约束下的权衡。核心逻辑已经分离到独立模块，GUI 代码主要是界面布局和事件处理。

2. **简化的围棋规则**：Go 实现采用了简化规则（无 Ko 规则、简化计分），这是为了控制项目范围，但架构上预留了扩展空间。

3. **AI 仅支持黑白棋**：由于时间限制，AI 只实现了黑白棋。但 AI 函数的设计是通用的，未来可以为五子棋和围棋添加类似的 AI 模块。

### 8.3 遇到的困难与解决

1. **Tkinter 回放模式的状态管理**
   - 问题：回放模式和正常模式需要不同的 UI 状态
   - 解决：引入 `_replay_mode` 标志和专用的 Enter/Exit 方法

2. **AI 回合的界面响应**
   - 问题：AI 计算时界面冻结
   - 解决：使用 `Tkinter.after()` 异步调度，加入 `_ai_thinking` 防止重入

3. **MCTS 性能调优**
   - 问题：模拟次数太多导致响应慢
   - 解决：设置合理的 `num_simulations=200` 和 `max_depth=60`

4. **账号数据持久化**
   - 问题：多次写入可能导致数据损坏
   - 解决：每次修改后立即写入完整 JSON，使用异常处理保证健壮性

### 8.4 未来改进方向

1. **网络对战**：实现基于 WebSocket 或 TCP 的客户端-服务器架构，支持多人在线对战。

2. **更完整的围棋规则**：实现 Ko 规则、标准领地计分、贴目（Komi）支持。

3. **五子棋和围棋 AI**：为五子棋实现 Minimax + Alpha-Beta 剪枝，为围棋实现简单的 MCTS。

4. **GUI 重构**：将 `GuiClient` 拆分为更细粒度的组件（BoardView、AccountView、ReplayController），或考虑使用 PyQt 重写。

5. **更丰富的统计**：按游戏类型分开统计战绩、对局历史查询、ELO 积分系统。

---

## 9. 附录

### 9.1 UML 类图

#### 9.1.1 系统分层架构图

```
┌──────────────────────────────────────────────────────────────┐
│                     表现层 (Presentation Layer)               │
│  ┌─────────────────────┐     ┌─────────────────────────────┐ │
│  │   ConsoleClient     │     │        GuiClient            │ │
│  │  (Text I/O, cmds)   │     │  (Tkinter Canvas, buttons)  │ │
│  └──────────┬──────────┘     └─────────────┬───────────────┘ │
└─────────────┼──────────────────────────────┼─────────────────┘
              │                              │
              │      ┌──────────────┐        │
              └──────►  GameFactory ◄────────┘
                     └──────┬───────┘
                            │ creates
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌──────────────────────────────────────────────────────────────┐
│                      服务层 (Service Layer)                   │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │  ReversiAI   │  │ AccountRepository │  │  GameRecorder  │ │
│  │  (AI策略)    │  │   (账号管理)      │  │   (录像记录)   │ │
│  └──────────────┘  └──────────────────┘  └────────────────┘ │
└──────────────────────────────────────────────────────────────┘
                            │
                            │ 调用
                            ▼
┌──────────────────────────────────────────────────────────────┐
│                      领域层 (Domain Layer)                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    Game (ABC)                         │   │
│  │  start, play_move, pass_turn, undo, resign            │   │
│  │  save_to_file, load_from_file, get_status, get_board  │   │
│  └──────────────────────────────────────────────────────┘   │
│            ▲                ▲                ▲               │
│            │                │                │               │
│  ┌─────────┴─────┐  ┌───────┴───────┐  ┌─────┴─────────┐    │
│  │  GomokuGame   │  │    GoGame     │  │  ReversiGame  │    │
│  │  (五子棋)     │  │    (围棋)     │  │   (黑白棋)    │    │
│  └───────────────┘  └───────────────┘  └───────────────┘    │
│                            │                                 │
│                            │ uses                            │
│                            ▼                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                     Board                             │   │
│  │  _grid: list[list[Cell]], size, get, set, is_inside   │   │
│  │  copy, clear                                          │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │                                   │
│  ┌───────────────────────┴──────────────────────────────┐   │
│  │                     Cell (Enum)                       │   │
│  │  EMPTY=".", BLACK="X", WHITE="O"                      │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

#### 9.1.2 核心类图

```mermaid
classDiagram
    direction TB

    class Game {
        <<abstract>>
        #_board: Board
        #_status: GameStatus
        #_current_player: Player
        +start(board_size: int)*
        +play_move(x: int, y: int)* bool
        +pass_turn()* bool
        +undo()* bool
        +resign()*
        +save_to_file(path: str)* bool
        +load_from_file(path: str)* bool
        +get_status() GameStatus
        +get_board() Board
        +get_current_player() Player
        +is_running() bool
    }

    class GomokuGame {
        -_move_history: list
        +DIRECTIONS: list
        +start(board_size: int)
        +play_move(x: int, y: int) bool
        +pass_turn() bool
        +undo() bool
        +resign()
        -_check_win(x, y) bool
        -_count_in_direction() int
        -_is_board_full() bool
        +get_move_count() int
    }

    class GoGame {
        -_captured_by_black: int
        -_captured_by_white: int
        -_consecutive_passes: int
        -_history: list~GoSnapshot~
        +VALID_SIZES: set
        +DIRECTIONS: list
        +start(board_size: int)
        +play_move(x: int, y: int) bool
        +pass_turn() bool
        +undo() bool
        -_get_group(x, y) set
        -_get_group_liberties(x, y) int
        -_capture_dead_groups() int
        +get_captured_stones() tuple
    }

    class ReversiGame {
        -_history: list~ReversiSnapshot~
        -_consecutive_no_move_passes: int
        +_DIRECTIONS: list
        +start(board_size: int)
        +play_move(x: int, y: int) bool
        +pass_turn() bool
        +undo() bool
        -_find_flips(x, y, player) list
        -_get_legal_moves(player) list
        -_finalize_game()
        +get_legal_moves(player) list
    }

    class Board {
        -_size: int
        -_grid: list~list~Cell~~
        +size: int
        +is_inside(x, y) bool
        +get(x, y) Cell
        +set(x, y, value)
        +copy() Board
        +clear()
    }

    class Cell {
        <<enum>>
        EMPTY = "."
        BLACK = "X"
        WHITE = "O"
    }

    class GameStatus {
        <<enum>>
        RUNNING
        BLACK_WIN
        WHITE_WIN
        DRAW
        BLACK_RESIGNED
        WHITE_RESIGNED
    }

    class Player {
        <<enum>>
        BLACK
        WHITE
        +opposite() Player
        +to_cell() Cell
    }

    class GameFactory {
        +create_game(game_type: str)$ Game
        +get_supported_games()$ list~str~
    }

    Game <|-- GomokuGame
    Game <|-- GoGame
    Game <|-- ReversiGame
    GomokuGame --> Board
    GoGame --> Board
    ReversiGame --> Board
    Board --> Cell
    Game --> GameStatus
    Game --> Player
    GameFactory ..> GomokuGame : creates
    GameFactory ..> GoGame : creates
    GameFactory ..> ReversiGame : creates
```

#### 9.1.3 服务层类图

```mermaid
classDiagram
    direction TB

    class AccountRepository {
        -_path: str
        -_accounts: Dict~str, UserAccount~
        +register(username, password) UserAccount
        +authenticate(username, password) UserAccount
        +record_result(username, is_win)
        +get_user(username) UserAccount
        +get_all_users() list
        +delete_user(username) bool
        -_load_from_disk()
        -_save_to_disk()
    }

    class UserAccount {
        <<dataclass>>
        +username: str
        +password_hash: str
        +total_games: int
        +wins: int
        +win_rate: float
        +to_dict() dict
        +from_dict(data)$ UserAccount
    }

    class GameRecorder {
        -_moves: list~MoveRecord~
        -_game_type: str
        -_board_size: int
        -_black_username: str
        -_white_username: str
        +start_new_game(type, size, usernames)
        +record_move(player, action, x, y)
        +save_to_file(path) bool
        +get_moves() list
        +to_dict() dict
    }

    class MoveRecord {
        <<dataclass>>
        +game_type: str
        +player: str
        +action: str
        +x: int
        +y: int
        +move_index: int
    }

    class ReversiAI {
        <<module>>
        +POSITION_WEIGHTS: list
        +choose_random_move(game) tuple
        +choose_weighted_move(game) tuple
        +choose_mcts_move(game) tuple
    }

    class MCTSNode {
        +game_state: ReversiGame
        +parent: MCTSNode
        +move: tuple
        +children: list
        +visits: int
        +wins: float
        +untried_moves: list
        +ucb1_score() float
        +best_child() MCTSNode
        +expand() MCTSNode
        +is_fully_expanded() bool
        +is_terminal() bool
    }

    AccountRepository --> UserAccount : manages
    GameRecorder --> MoveRecord : contains
    ReversiAI --> MCTSNode : uses
```

#### 9.1.4 客户端类图

```mermaid
classDiagram
    direction TB

    class ConsoleClient {
        -_game: Game
        -_game_type: str
        -_show_hints: bool
        -_max_undos_per_game: int
        -_undo_count: int
        -_black_controller: str
        -_white_controller: str
        -_recorder: GameRecorder
        -_accounts: AccountRepository
        -_black_user: UserAccount
        -_white_user: UserAccount
        +HINT_LINE: str
        +CONTROLLER_HUMAN: str
        +CONTROLLER_AI1/AI2/AI3: str
        +run()
        -_game_loop()
        -_execute_command(cmd) bool
        -_execute_ai_turn()
        -_print_board()
        -_print_result()
        -_login_or_register_player(role)
        -_update_account_stats_on_game_end()
    }

    class GuiClient {
        -_game: Game
        -_game_type: str
        -_board_size: int
        -_undo_count: int
        -_black_controller: str
        -_white_controller: str
        -_ai_thinking: bool
        -_accounts: AccountRepository
        -_recorder: GameRecorder
        -_replay_mode: bool
        -_replay_data: dict
        -_replay_index: int
        -_root: Tk
        -_canvas: Canvas
        +CELL_SIZE: int
        +STONE_RADIUS: int
        +PADDING: int
        +AI_DELAY_MS: int
        +run()
        -_build_ui()
        -_start_game()
        -_update_display()
        -_draw_board()
        -_on_canvas_click(event)
        -_execute_ai_turn()
        -_enter_replay_mode()
        -_apply_next_replay_move()
        -_exit_replay_mode()
    }

    ConsoleClient --> Game : uses
    ConsoleClient --> GameFactory : uses
    ConsoleClient --> AccountRepository : uses
    ConsoleClient --> GameRecorder : uses
    GuiClient --> Game : uses
    GuiClient --> GameFactory : uses
    GuiClient --> AccountRepository : uses
    GuiClient --> GameRecorder : uses
```

#### 9.1.5 模块依赖关系总结

| 模块 | 依赖 | 被依赖 |
|------|------|--------|
| `Cell` | (无) | `Board`, `Game`, 客户端 |
| `Board` | `Cell` | `Game`, `GomokuGame`, `GoGame`, `ReversiGame` |
| `Player`, `GameStatus` | `Cell` | `Game`, 客户端 |
| `Game` (ABC) | `Board`, `Player`, `GameStatus` | `GameFactory`, 客户端 |
| `GomokuGame` | `Game`, `Board`, `Cell` | `GameFactory` |
| `GoGame` | `Game`, `Board`, `Cell` | `GameFactory` |
| `ReversiGame` | `Game`, `Board`, `Cell` | `GameFactory`, `ReversiAI` |
| `GameFactory` | `GomokuGame`, `GoGame`, `ReversiGame` | `ConsoleClient`, `GuiClient` |
| `ReversiAI` | `ReversiGame`, `Player` | `ConsoleClient`, `GuiClient` |
| `UserAccount` | (无) | `AccountRepository` |
| `AccountRepository` | `UserAccount` | `ConsoleClient`, `GuiClient` |
| `MoveRecord` | (无) | `GameRecorder` |
| `GameRecorder` | `MoveRecord`, `Player` | `ConsoleClient`, `GuiClient` |
| `ConsoleClient` | `Game`, `GameFactory`, `AccountRepository`, `GameRecorder`, `ReversiAI` | `main.py` |
| `GuiClient` | `Game`, `GameFactory`, `AccountRepository`, `GameRecorder`, `ReversiAI` | `main_gui.py` |

#### 9.1.6 状态快照类（用于悔棋）

```
┌─────────────────────────────────────────┐
│            GoSnapshot                   │
│            <<dataclass>>                │
├─────────────────────────────────────────┤
│ + board: Board                          │
│ + current_player: Player                │
│ + captured_by_black: int                │
│ + captured_by_white: int                │
│ + consecutive_passes: int               │
│ + status: GameStatus                    │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│          ReversiSnapshot                │
│            <<dataclass>>                │
├─────────────────────────────────────────┤
│ + board: Board                          │
│ + current_player: Player                │
│ + status: GameStatus                    │
│ + consecutive_no_move_passes: int       │
└─────────────────────────────────────────┘
```

悔棋机制说明：
- **五子棋 (GomokuGame)**：使用简单的 `_move_history: list[tuple[int, int, Player]]` 记录每步落子，悔棋时恢复单个格子即可
- **围棋 (GoGame)**：使用 `GoSnapshot` 完整快照，因为一步落子可能触发多个提子
- **黑白棋 (ReversiGame)**：使用 `ReversiSnapshot` 完整快照，因为一步落子可能翻转多个棋子

### 9.2 关键命令行示例

#### 启动控制台客户端
```bash
cd src
python main.py
```

#### 启动图形界面
```bash
cd src
python main_gui.py
```

#### 运行 AI 自博弈测试
```bash
cd src
# AI1 vs AI2，20 局
python reversi_ai_battle.py 20 1v2

# AI2 vs AI3，20 局
python reversi_ai_battle.py 20 2v3

# AI1 vs AI3，20 局
python reversi_ai_battle.py 20 1v3
```

#### 回放录像
```bash
cd src
python replay_console.py path/to/game.replay.json
```

#### 运行基础测试
```bash
cd test
python smoke-test-1.py
python smoke-test-2.py
```

### 9.3 仓库与演示链接

- **[代码仓库](https://github.com/CXF233/BoardGamePlatform)**: https://github.com/CXF233/BoardGamePlatform
- **演示视频**: https://cloud.tsinghua.edu.cn/d/a0c63e7ef3a344099861/

---

*报告结束*
