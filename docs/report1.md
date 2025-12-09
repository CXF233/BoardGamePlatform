# 棋类对战平台 · 第一阶段设计文档

[toc]

## 1. 系统概述（游戏平台整体思路）

本项目的目标是实现一个**通用的棋类对战平台**，在同一套框架下同时支持五子棋和围棋，而不是分别写两个互不相干的小程序。为此，设计时我刻意将“规则逻辑”和“交互界面”拆分开来：与棋盘状态、落子规则、胜负判断相关的部分全部放在后端抽象中；前端只负责接受用户操作、调用统一的游戏接口，并以不同形式展示结果。

当前平台包含两种前端形态：

- 基于命令行的 `ConsoleClient`：通过文本输入指令完成对局，是最基础、最直观的调试入口。
- 基于 Tkinter 的 `GuiClient`：通过图形界面展示棋盘，支持鼠标点选落子和按钮操作，是命令行客户端的可视化替代方案。

两种前端完全复用同一套后端逻辑：最底层是维护棋盘状态的 `Board` 类；中间层是抽象的 `Game` 以及其两个具体实现 `GomokuGame` 和 `GoGame`，分别封装五子棋和简化围棋的规则；前端层的 `ConsoleClient` 和 `GuiClient` 都只通过 `Game` 抽象与游戏交互，不直接依赖具体棋类。为了在运行时根据用户选择创建相应的游戏对象，引入了一个简单工厂 `GameFactory`，将字符串（例如 `"gomoku"` 或 `"go"`）映射到对应的 `Game` 实例。

在这种设计下，无论是五子棋还是围棋，程序的启动流程、对局状态维护、保存/读取等逻辑都由后端统一处理；前端只负责把“落子、悔棋、虚着、认输、存档、读档”等操作转发给 `Game`，再根据返回结果进行文本输出或图形刷新。未来如果要新增棋类，只需要再实现一个 `Game` 的子类，并在工厂中注册即可。这样既满足了“支持多种棋类对战”的课程要求，也为之后的扩展留出了空间。

- **[代码仓库](https://github.com/CXF233/BoardGamePlatform)**: https://github.com/CXF233/BoardGamePlatform
- **演示视频**: https://cloud.tsinghua.edu.cn/d/a0c63e7ef3a344099861/

---

## 2. 设计模式与总体架构（简单工厂 + 分层 + OOP 原则）

在模式选择上，本项目主要使用了**简单工厂模式**和显式的**分层架构**，配合若干面向对象设计原则（单一职责、开闭原则、依赖倒置等），避免为了“展示模式”而刻意堆砌复杂结构。

### 2.1 简单工厂模式

`GameFactory` 提供统一的：

- `create_game(game_type: str) -> Game | None`
- `get_supported_games() -> list[str]`

在内部根据字符串类型创建 `GomokuGame` 或 `GoGame` 实例。`ConsoleClient` 和 `GuiClient` 都：

- 不需要直接 `import GomokuGame` 或 `GoGame`；
- 只依赖 `Game` 抽象和工厂。

今后如果扩展新的棋类（如带禁手的五子棋变体），可以增加一个实现 `Game` 接口的类，并在工厂中增加分支即可，现有前端代码无需修改核心控制流程。

### 2.2 分层架构

项目自然分为三层：

- **领域层（Domain）**：`Game` 抽象及其子类 `GomokuGame`、`GoGame`，负责规则逻辑和对局状态维护。
- **数据层（Model）**：`Board` 及相关枚举 `Cell`，负责棋盘数据结构的存取，不参与规则判断。
- **表示层（Presentation）**：命令行客户端 `ConsoleClient` 和图形界面客户端 `GuiClient`，负责输入解析、界面展示与错误提示。

`Board` 只负责保存棋盘格状态，提供 `get` / `set` / `is_inside` 等基础操作，不做任何“合不合法的一步棋”的判断；规则判断（如五子连珠、围棋提子与终局计分）全部放在各自的 `Game` 子类中。`ConsoleClient` 和 `GuiClient` 则只负责解析用户的指令或鼠标操作并调用 `Game` 的方法，不参与规则细节。

### 2.3 面向对象设计原则

- **单一职责**：  
  - `Board` 专注“棋盘数据结构”；  
  - `GomokuGame` 专注“五子棋规则与状态”；  
  - `GoGame` 专注“围棋规则与状态”；  
  - `ConsoleClient` 与 `GuiClient` 专注“交互层”；  
  - `GameFactory` 专注“对象创建”。

- **开闭原则**：  
  - `Game` 抽象定义了一套稳定接口：`start`、`play_move`、`pass_turn`、`undo`、`resign`、`get_status`、`get_board`、`save_to_file`、`load_from_file`。在保持接口不变的前提下，可以增加新的 `Game` 实现或调整内部实现，而前端代码不需要修改。

- **依赖倒置**：  
  - 高层模块（`ConsoleClient`、`GuiClient`）只依赖 `Game` 抽象，而不是具体的 `GomokuGame` 或 `GoGame`。  
  - 哪怕以后替换为新的围棋实现，只要保持 `Game` 接口不变，前端层无需变动。

- **将交互策略与规则逻辑分离**：  
  - 与棋盘状态强相关的逻辑（如五连检测、提子、计分）全部放在 `Game` 子类中；  
  - 与“体验策略”相关的约束（例如“每局最多允许悔棋 3 次”）则放在 `ConsoleClient` 或 `GuiClient` 这一会话层和 UI 层中。

---

## 3. 核心类与模块介绍

本项目的核心模块可以从“抽象接口→具体规则→数据结构→前端客户端→工厂”这条链路进行理解。

### 3.1 抽象核心：`Game`

`Game` 是系统的抽象核心，作为抽象类或接口，定义了统一的方法集合，包括：

- `start(board_size: int) -> None`：初始化棋盘；
- `is_running() -> bool`：当前对局是否仍在进行；
- `play_move(x: int, y: int) -> bool`：在 `(x, y)` 点尝试落子；
- `pass_turn() -> bool`：虚着（围棋使用，五子棋视为非法）；
- `undo() -> bool`：悔棋；
- `resign() -> None`：认输；
- `get_status() -> GameStatus`：获取当前局面状态（对局中、黑胜、白胜、平局、某方认负等）；
- `get_board() -> Board`：获取棋盘快照，用于前端展示；
- `save_to_file(path: str) -> bool`：保存当前局面到文件；
- `load_from_file(path: str) -> bool`：从文件加载局面并替换当前对局。

这些方法共同定义了“棋局”对外可见的行为，五子棋和围棋只是在各自实现中填充不同的规则细节。

### 3.2 棋盘数据结构：`Board` 与 `Cell`

`Board` 是底层的通用棋盘类，维护一个 `N×N` 的网格，以二维数组或列表存储每个交叉点的状态。状态由枚举 `Cell` 表示，例如：

- `Cell.EMPTY`：空点；
- `Cell.BLACK`：黑子；
- `Cell.WHITE`：白子。

`Board` 提供的方法包括：

- `size: int`：棋盘大小；
- `is_inside(x: int, y: int) -> bool`：检查 `(x, y)` 是否在棋盘范围内；
- `get(x: int, y: int) -> Cell`：读取某格状态；
- `set(x: int, y: int, value: Cell) -> None`：写入某格状态。

它不关心一个落子是否违反规则，只保证数据结构正确。`GomokuGame` 和 `GoGame` 共享同一棋盘容器，无需重复实现类似结构。

### 3.3 五子棋规则实现：`GomokuGame`

`GomokuGame` 是 `Game` 的具体实现之一，封装五子棋规则。其内部主要维护：

- 当前棋盘 `board: Board`；
- 当前执子方 `current_player: Player`；
- 对局状态 `status: GameStatus`；
- 走子历史栈 `move_history`（用于悔棋）。

落子时，`play_move(x, y)` 的典型流程为：

1. 检查 `(x, y)` 是否在棋盘内且该位置为空；
2. 将当前玩家的棋子落下；
3. 在水平方向、竖直方向和两条对角线上，以新落子的点为中心统计连续同色棋子数；只要某个方向连续数量达到 5 及以上，就判当前玩家获胜；
4. 若棋盘已满且未出现五连，则判平局；
5. 若仍在对局中，则切换当前玩家。

悔棋通过弹出历史栈中的最后一步，将对应位置恢复为空，并切换当前玩家。保存和读取采用简单文本格式，记录棋种标识 `"gomoku"`、棋盘大小、当前玩家以及 N 行当前棋盘布局（使用 `.`、`X`、`O` 表示空点和棋子）。

### 3.4 围棋规则实现：`GoGame`

`GoGame` 是 `Game` 的另一种实现，用于处理简化版围棋。它在 `board`、`current_player`、`status` 的基础上，还维护：

- 黑方提子数 `captured_black: int`；
- 白方提子数 `captured_white: int`；
- 连续虚着次数 `consecutive_passes: int`；
- 快照栈 `snapshots`，用于支持围棋更复杂的悔棋需求。

落子逻辑中，`play_move(x, y)` 的大致过程为：

1. 检查位置是否合法（在棋盘内、且为空点）；
2. 暂时在该位置落子；
3. 查找所有相邻的对方棋块，对每个连通块计算“气”（相邻空点数）；若某个对方棋块气为 0，则整体从棋盘移除，并累加对应方的提子数；
4. 随后检查新落子形成的己方棋块是否还有气，如果没有，则视为自杀，整步回退并返回失败；
5. 如果合法，更新状态并切换当前玩家，同时清零连续虚着计数。

虚着由 `pass_turn()` 处理，记录连续虚着次数，当两方连续虚着时自动判终局。终局时，使用一个简化的计分规则：

- `score_black = 棋盘上黑子数量 + captured_black`
- `score_white = 棋盘上白子数量 + captured_white`

比较分数，决定黑胜、白胜或平局。

由于围棋的状态变化比五子棋复杂，`GoGame` 在每次落子或执行虚着前，会将棋盘状态、当前玩家、提子数、连续虚着次数以及对局状态等打包成快照压入栈中；悔棋时只需从栈中弹出快照并整体恢复。

`GoGame` 的存档格式在五子棋基础上额外记录双方提子数，例如：

```text
go
9
white
3 1
.........
....X....
...（后续 N 行棋盘）...
```

### 3.5 命令行客户端：`ConsoleClient`

`ConsoleClient` 是命令行下的前端入口，不关心具体规则，只负责交互。在 `run()` 中，它的流程是：

1. 打印欢迎信息，调用 `GameFactory.get_supported_games()` 提示当前支持的棋类列表；
2. 通过 `_get_game_type()` 读取用户输入的棋类（如 `"gomoku"` 或 `"go"`），调用 `GameFactory.create_game` 创建具体游戏实例；
3. 根据棋类类型，调用 `_get_board_size()` 读取棋盘大小：

   * 五子棋允许 8–19 的任意整数；
   * 围棋仅允许 9、13、19 等常用尺寸；
4. 调用 `game.start(board_size)` 初始化对局，并进入主循环 `_game_loop()`。

在主循环中，`ConsoleClient` 负责：

* 使用 `_print_board()` 以文本形式打印棋盘和坐标；
* 调用 `get_status()` 判断对局是否结束，并在结束时调用 `_print_result()` 输出结局；
* 通过 `get_current_player()` 显示当前执子方；
* 根据 `_show_hints` 标志决定是否输出一行命令提示（如 `Commands: move x y | undo | pass | resign | save f | load f | restart | help | showhint | hidehint | exit`）；
* 使用 `input("> ")` 读入一行用户命令，交由 `_execute_command()` 解析；
* 在 `_execute_command()` 中，解析并处理包括 `move`、`pass`、`undo`、`resign`、`save`、`load`、`restart`、`help`、`showhint`、`hidehint`、`exit` 等命令，并针对非法指令或参数输出错误提示。

命令行客户端在这一层实现了“每局最多悔棋三次”的策略：通过 `_max_undos_per_game` 和 `_undo_count` 控制悔棋次数，超过限额不再调用 `game.undo()`，而是直接给出提示信息。

### 3.6 图形界面客户端：`GuiClient`

`GuiClient` 是基于 Tkinter 的图形界面前端，实现于 `GuiClient.py` 中，入口文件为 `main_gui.py`。其设计特点如下：

* 使用 Tkinter 创建主窗口，标题为“Board Game Platform”，窗口固定大小；
* 顶部使用 `ttk.Combobox` 提供棋类选择（`"gomoku"`、`"go"`），以及棋盘大小选择：

  * 当选择五子棋时，棋盘大小可选 8–19；
  * 当选择围棋时，棋盘大小限制在 9、13、19；
* 点击“Start Game / Restart” 按钮时，通过 `GameFactory.create_game` 创建相应的 `Game` 实例，并调用 `start(board_size)` 初始化对局；
* 中间区域使用 `tk.Canvas` 绘制棋盘：

  * 根据棋盘大小计算画布尺寸，绘制网格线；
  * 对于围棋，在常见坐标（如 9 路盘 `(2,2)、(6,2)、(4,4)、(2,6)、(6,6)`）绘制星位；
  * 遍历 `Board` 中的状态，为每个非空点绘制黑子或白子（圆形填充）；
  * 在画布外侧绘制坐标刻度（0–N-1）；
* 用户在棋盘上点击时，`_on_canvas_click` 将鼠标坐标转换为棋盘坐标 `(x, y)` 并调用 `game.play_move(x, y)`，若落子非法则在右侧消息栏中显示错误提示。

右侧控制面板使用一组按钮和标签管理对局：

* 标签显示当前执子方（`Current: Black (●)` / `Current: White (○)`）；
* 标签显示对局状态（Running / Black wins / White wins / Draw / Black resigned / White resigned）；
* 按钮包括：`Undo`、`Pass`、`Resign`、`Save`、`Load`、`Restart`、`Exit`；
* 底部消息标签用于显示错误信息或操作反馈；
* 额外维护每局悔棋次数，并通过标签显示 `Undos: x/3`。

与命令行类似，`GuiClient` 也在前端层实现了悔棋次数限制：`_max_undos_per_game = 3`，`_undo_count` 记录已经成功执行的悔棋次数。若点击 `Undo` 时已达上限，则在界面下方提示“Max undos reached”。

保存与加载按钮通过 `tkinter.filedialog` 弹出文件选择对话框，并调用 `game.save_to_file(path)` / `game.load_from_file(path)` 完成交互。加载成功后会：

* 重置悔棋计数；
* 根据载入局面的棋盘大小调整画布尺寸与尺寸选择框的显示；
* 刷新棋盘与状态显示。

### 3.7 工厂类：`GameFactory`

`GameFactory` 是一个简单工厂类，对外暴露：

* `create_game(game_type: str) -> Game | None`：根据 `"gomoku"` 或 `"go"` 创建对应的 `GomokuGame` 或 `GoGame` 实例，若类型未知则返回 `None`；
* `get_supported_games() -> list[str]`：返回当前支持的棋类列表（目前为 `["gomoku", "go"]`）。

命令行客户端和 GUI 客户端均通过工厂统一获取游戏对象，从而在前端层只依赖字符串与抽象接口。

---

## 4. UML 类图

使用 Mermaid 描述主要类之间的关系如下：

```mermaid
classDiagram
    direction LR

    class Game {
      <<abstract>>
      +start(board_size:int) void
      +is_running() bool
      +get_current_player() Player
      +play_move(x:int, y:int) bool
      +pass_turn() bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class GomokuGame {
      -board: Board
      -current_player: Player
      -status: GameStatus
      -move_history: list
      +start(board_size:int) void
      +play_move(x:int, y:int) bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class GoGame {
      -board: Board
      -current_player: Player
      -status: GameStatus
      -captured_black:int
      -captured_white:int
      -consecutive_passes:int
      -snapshots: list
      +start(board_size:int) void
      +play_move(x:int, y:int) bool
      +pass_turn() bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class Board {
      +size:int
      -cells: list
      +is_inside(x:int, y:int) bool
      +get(x:int, y:int) Cell
      +set(x:int, y:int, cell:Cell) void
    }

    class ConsoleClient {
      -_game: Game
      -_game_type: str
      -_show_hints: bool
      -_max_undos_per_game:int
      -_undo_count:int
      +run() void
      -_game_loop() void
      -_execute_command(cmd:str) bool
      -_print_board() void
      -_print_result() void
    }

    class GuiClient {
      -_game: Game
      -_game_type: str
      -_board_size:int
      -_max_undos_per_game:int
      -_undo_count:int
      -_root: Tk
      -_canvas: Canvas
      +run() void
      -_build_ui() void
      -_start_game() void
      -_update_display() void
      -_on_canvas_click(event) void
      -_on_undo() void
      -_on_pass() void
      -_on_resign() void
      -_on_save() void
      -_on_load() void
    }

    class GameFactory {
      +create_game(game_type:str) Game
      +get_supported_games() list~str~
    }

    class GameStatus {
    }
    class Player {
    }
    class Cell {
    }

    Game <|-- GomokuGame
    Game <|-- GoGame
    GomokuGame --> Board
    GoGame --> Board
    ConsoleClient --> Game
    ConsoleClient --> GameFactory
    GuiClient --> Game
    GuiClient --> GameFactory
    GameFactory --> GomokuGame
    GameFactory --> GoGame
    Game --> GameStatus
    Game --> Player
    Board --> Cell
```

---

## 5. 功能实现说明

本阶段的关键功能包含：交替落子、胜负判断、围棋提子与虚着、悔棋、认输、局面保存与加载、异常处理和指令解析 / GUI 操作等。

### 5.1 交替落子与状态切换

在所有 `Game` 实现中，都通过 `current_player: Player` 字段表示当前执子方。每次执行合法落子后，都会切换当前玩家。前端层通过 `get_current_player()` 获取当前执子方，并在命令行或 GUI 上显示：

* Console：`Current player: Black (X)` / `Current player: White (O)`；
* GUI：`Current: Black (●)` / `Current: White (○)`。

落子操作总是通过 `play_move(x, y)` 完成：先检查坐标合法性和空位，再进入具体棋类的规则逻辑。如果返回 `False`，前端会输出或显示“落子非法”的提示信息。

### 5.2 五子棋的胜负判断

由 `GomokuGame` 实现。每次落子后，以新落子的位置为中心，在水平、垂直和两条对角线方向上统计连续同色棋子数；如果任一方向上连续棋子数达到 5 个及以上，则将 `status` 置为 `BLACK_WIN` 或 `WHITE_WIN`。若棋盘已经全部落满，且未出现五连，则将 `status` 置为 `DRAW`。`get_status()` 会返回相应状态枚举，命令行和 GUI 前端在检测到对局结束后，分别打印或显示“Black wins!”、“White wins!”或“Draw!”等信息。

### 5.3 围棋中的提子、自杀判断与虚着终局

在 `GoGame` 中实现简化版规则：

* **提子逻辑**：
  在 `play_move(x, y)` 中，暂时将当前棋子放入棋盘后，会检查所有相邻的对方棋块，并通过 BFS/DFS 计算每个连通块的气数（相邻空点数量）。若某个对方棋块气为 0，则将该块所有棋子从棋盘中移除，并相应增加当前玩家的提子数。

* **自杀判断**：
  提子后，再检查新落子形成的己方棋块。如果该棋块的气也为 0，则认定为自杀，撤销此次落子和可能的提子，将局面恢复到落子前快照，并返回失败。

* **虚着与终局**：
  `pass_turn()` 用于实现虚着。每次虚着时，`consecutive_passes` 递增；如果下一轮不是虚着（即执行了落子），则清零计数。当连续两次虚着发生（双方都选择不再落子）时，对局结束：

  * 统计棋盘上黑白棋子数量；
  * 计算简化得分：

    * `score_black = 黑子数量 + captured_black`
    * `score_white = 白子数量 + captured_white`
  * 分数高的一方获胜，若相等则判平局。

该实现忽略了打劫等复杂规则，但足以满足本阶段的课程要求。

### 5.4 悔棋功能

* **五子棋**：
  `GomokuGame` 使用走子历史栈保存每一步落子的信息。`undo()` 时，从栈顶弹出最近一步，将对应位置恢复为空，并切换当前玩家。如果栈为空，表示没有可悔的棋，返回 `False`。

* **围棋**：
  由于涉及提子和计分，`GoGame` 在每次执行落子或虚着前，会将当前棋盘、当前玩家、提子数、连续虚着次数和对局状态等打包成快照压入栈中。`undo()` 时从栈顶取出快照并整体恢复，从而保证所有与该步相关的状态都正确回滚。

* **悔棋次数上限**：
  命令行客户端 `ConsoleClient` 在前端层实现了每局可悔棋次数上限 `_max_undos_per_game = 3`；每次成功执行 `game.undo()` 后，`_undo_count` 增加 1。当用户再次输入 `undo` 且已达到上限时，客户端输出“已达到本局最大悔棋次数”之类的提示，而不再调用后端。
  GUI 客户端 `GuiClient` 也维持了类似的逻辑：内部同样记录 `_max_undos_per_game = 3` 和 `_undo_count`，在点击“Undo”按钮时检查次数；超过上限则在界面右侧显示“Max undos reached”。

### 5.5 认输与对局结束

`resign()` 在两个 `Game` 实现中都表示当前玩家主动认输，会将状态 `status` 置为 `BLACK_RESIGNED` 或 `WHITE_RESIGNED`。前端层在检测到状态不再为 `RUNNING` 时，会输出“某方认负”的提示，并在命令行中退出对局循环；在 GUI 中，则将当前玩家标签更新为“Game Over”并禁用 `Undo`、`Pass`、`Resign` 等按钮。

### 5.6 局面保存与读取

保存与读取封装在抽象的 `save_to_file(path)` 和 `load_from_file(path)` 中，具体格式由各自的 `Game` 实现决定：

* **五子棋存档格式**（示例）：

  ```text
  gomoku
  10
  black
  ..........
  ....X.....
  ...（后续 N 行）...
  ```

  其中第一行是棋种标识 `"gomoku"`，第二行是棋盘大小，第三行是当前玩家（`"black"` 或 `"white"`），之后 N 行描述棋盘状态，使用 `.` 表示空点，`X` 表示黑子，`O` 表示白子。

* **围棋存档格式**（示例）：

  ```text
  go
  9
  white
  3 1
  .........
  ...X.....
  ...（后续 N 行）...
  ```

  多出的 `3 1` 表示黑方与白方的提子数。

读取时，如果文件内容不符合预期格式（棋种标识不匹配、棋盘大小超范围、玩家字符串错误、行长度不符、字符非法等），`load_from_file` 会返回 `False`，前端据此输出“加载失败（存档无效或文件有误）”之类提示。读取成功时，命令行和 GUI 都会用加载的局面替换当前对局，并重置悔棋计数。

### 5.7 指令解析与 GUI 控件行为

* **命令行指令解析**：
  `_execute_command()` 中解析如下指令：

  * `move x y`：调用 `play_move(x, y)`，非法则提示原因；
  * `pass`：调用 `pass_turn()`，在五子棋下会提示“Pass 不可用”；
  * `undo`：受限于前端维护的悔棋次数上限；
  * `resign`：调用 `resign()` 并结束对局；
  * `save filename` / `load filename`：调用对应的保存/读取接口；
  * `restart`：重新选择棋类和棋盘大小，相当于在同一客户端里重开一局；
  * `help`：输出所有命令说明；
  * `showhint` / `hidehint`：控制是否在每回合前显示命令提示行；
  * `exit`：退出整个程序。

  对于未知指令或参数数量不匹配，客户端会输出统一的错误提示和合法命令列表。

* **GUI 控件行为**：
  `GuiClient` 中的按钮与鼠标事件对应以下行为：

  * 点击棋盘：计算棋盘坐标 `(x, y)`，调用 `play_move(x, y)`，失败则在右侧消息标签中显示“Invalid move at (x, y)”；
  * `Undo` 按钮：调用 `undo()`，并受悔棋次数上限限制；
  * `Pass` 按钮：调用 `pass_turn()`，若当前为五子棋则显示“Pass not allowed in Gomoku”；
  * `Resign` 按钮：弹出确认对话框，确定后调用 `resign()`；
  * `Save` / `Load` 按钮：通过文件对话框选择路径，分别调用 `save_to_file()` / `load_from_file()`；
  * `Restart` 按钮：重新读取当前选择的棋类和棋盘大小，并通过工厂创建新 `Game` 实例并 `start()`；
  * `Exit` 按钮：退出 Tkinter 主循环。

---

## 6. 游戏交互流程（命令行与图形界面）

### 6.1 命令行交互流程

从命令行用户视角看，交互流程是一个不断重复的循环：**打印局面 → 显示状态 → 读入指令 → 解析执行 → 更新状态**。

具体步骤为：

1. `ConsoleClient.run()` 启动程序，打印欢迎信息和支持的游戏列表；
2. 读取棋类类型，使用 `GameFactory.create_game` 创建 `Game` 实例；
3. 根据棋类读取棋盘大小，调用 `start(board_size)` 初始化局面；
4. 进入 `_game_loop()`：

   * `get_board()` 并通过 `_print_board()` 打印带行列编号的局面；
   * `get_status()` 判断对局是否结束，若已结束则调用 `_print_result()` 输出结局并跳出循环；
   * `get_current_player()` 打印当前执子方；
   * 根据 `_show_hints` 标志决定是否输出命令提示行；
   * 通过 `input("> ")` 读取一行命令，调用 `_execute_command()` 解析；
   * 命令执行可能修改局面（落子、悔棋、虚着、认输、加载存档等），下一轮循环会看到更新后的棋盘和状态。

这种交互模式简单清晰，便于调试与验证逻辑。

### 6.2 图形界面交互流程

在图形界面下，交互流程本质相同，只是“读入命令”被替换为“响应 GUI 事件”。

1. `run_gui()` 创建 `GuiClient` 并启动 Tkinter 主循环；
2. 用户在下拉框中选择棋类（Gomoku/Go）、在大小下拉框中选择棋盘尺寸，点击 `Start Game`；
3. `GuiClient` 通过工厂创建 `Game` 实例并调用 `start(board_size)`，随后：

   * 根据棋盘大小调整 Canvas 尺寸；
   * 绘制网格线、（对于围棋）星位、以及当前棋子；
   * 更新当前玩家与状态标签；
4. 用户通过以下方式与游戏交互：

   * 点击棋盘上的格点 → 触发 `_on_canvas_click` → 调用 `play_move(x, y)`；
   * 点击 `Undo` / `Pass` / `Resign` 等按钮 → 调用对应的 `Game` 方法；
   * 点击 `Save` / `Load` → 与文件对话框交互并调用保存/加载；
   * 点击 `Restart` → 再次读取当前选择的棋类和棋盘大小，创建新 `Game` 实例并 `start()`。
5. 每次操作后，`GuiClient` 都通过 `_update_display()` 刷新整个棋盘和状态，形成一个“事件 → 更新状态 → 重绘界面”的循环。

两种前端本质上利用了同一条逻辑链路，只是输入方式（命令行字符串 vs 鼠标+按钮）和输出方式（文本 vs 画布）不同。

---

## 7. 测试示例（典型运行过程）

### 7.1 命令行模式测试示例

在项目根目录执行：

```bash
python src/main.py
```

程序打印欢迎信息，提示可选棋类，并显示：

```text
Available games: gomoku, go
Select game type:
```

输入：

```text
gomoku
```

在提示棋盘大小时输入 `10`，程序会显示一个 10×10 的空棋盘，并提示当前玩家为 Black (X)。此时输入：

```text
> move 5 5
```

可以看到第 5 行第 5 列从 `.` 变成 `X`，当前玩家变为 White (O)。再次输入：

```text
> move a b
```

会收到“坐标必须是整数”的提示。连续多次输入 `undo` 可以观察悔棋行为，当达到预设的悔棋次数上限时，客户端会提示“已达到本局最大悔棋次数”。

保存和读取测试可以在下了几步棋之后执行：

```text
> save gomoku_test.txt
> exit
```

重新启动程序，再次进入五子棋模式，然后执行：

```text
> load gomoku_test.txt
```

可以看到棋盘恢复到保存时的局面，当前玩家也与存档一致。

围棋模式下，选择 `go` 并使用 9×9 棋盘，输入类似序列：

```text
> move 4 4
> move 5 4
> move 4 5
> pass
> pass
```

可以观察到某些棋块被提走，以及最终按“存活棋子 + 提子数”的规则判决胜负。

### 7.2 图形界面模式测试示例

在项目根目录执行：

```bash
python src/main_gui.py
```

启动后，会显示一个窗口：

1. 在顶部选择 `gomoku`，棋盘大小选择 `15`，点击 `Start Game`；
2. 在棋盘任意交叉点点击，可以看到对应位置出现黑子/白子，右侧“Current”标签在黑白之间切换；
3. 连续点击数次 `Undo`，观察棋盘上最近几步依次撤回，同时右侧 Undo 计数从 `0/3` 增加至 `3/3`，第四次点击时，底部消息显示“Max undos reached”，棋盘不会再发生变化；
4. 点击 `Save`，选择一个路径保存当前局面；点击 `Restart` 重新开局；再点击 `Load`，选择刚才保存的文件，可以看到棋盘恢复为存档状态；
5. 切换游戏类型为 `go`，棋盘大小选择 `9`，点击 `Start Game`，可以看到棋盘背景为木色、带有围棋星位；通过点击棋盘落子、点击 `Pass` 两次，可以观察终局状态变化。

这些测试覆盖了绝大部分交互路径，对本阶段功能（落子规则、胜负判断、提子与虚着、悔棋、保存与读取、前端交互逻辑）形成了较完整的手工验证。

---

## 8. 可扩展性与面向对象思想体现

从扩展性的角度看，抽象和分层设计带来的收益主要体现在：

* **新增棋类的成本较低**：
  若要实现新的棋类（如带禁手的变体五子棋），只需新增一个实现 `Game` 的类，在内部维护自己的局面状态和规则逻辑；然后在 `GameFactory.create_game` 中增加对应分支。命令行客户端和 GUI 客户端只需要更新可选棋类列表和少量文案，无需重写交互流程。

* **前端可自由更换**：
  当前已经有 `ConsoleClient` 和 `GuiClient` 两种前端。如果未来需要引入 Web 前端或其他图形库，只要新建一个前端类通过 `Game` 接口调用即可，不需要改动任何后端规则代码。

* **低耦合与高内聚**：

  * `Board` 只处理棋盘数据，不额外承担规则职责；
  * `GomokuGame` 和 `GoGame` 只处理各自规则，不与具体前端耦合；
  * `ConsoleClient` 与 `GuiClient` 处理输入解析与界面展示，不侵犯规则细节。
    各自模块内部高度内聚，模块之间依赖通过清晰接口连接。

* **统一抽象接口降低复杂度**：
  所有游戏逻辑对外只呈现为 `Game` 定义的那组方法。前端层的业务流程——“开始对局 → 重复：输入操作 → 调用 Game → 更新展示 → 检查终局”——对五子棋和围棋完全一致，使得多棋类支持不需要重复实现流程逻辑。

总体来看，面向对象思想不是体现在复杂继承层次，而是体现在：

* 职责清晰的模块划分；
* 合理抽象出的稳定接口；
* 控制依赖方向（高层依赖抽象，抽象依赖具体实现）；
* 在满足课程要求的前提下，保持代码结构简洁可维护。

---

## 9. 阶段总结（第一阶段完成度与后续计划）

从本课程第一阶段的要求来看，目前平台已经覆盖了核心功能：

* **规则与对局逻辑**：

  * 五子棋与简化围棋的规则完整实现；
  * 交替落子、胜负/终局判断、围棋提子与虚着、自杀判断等逻辑齐全；
  * 悔棋（含围棋快照回滚）、认输、局面保存与恢复均已实现。

* **前端交互与异常处理**：

  * 命令行客户端提供清晰的指令集和错误提示，可以处理不合法棋盘尺寸、非法坐标、不存在的命令、超过悔棋上限、存档格式错误等情况；
  * 图形界面客户端通过可视化棋盘和按钮提供直观交互，同样支持落子、悔棋、虚着、认输和存档/读档，并在界面上展示错误消息和对局状态。

* **架构与可扩展性**：

  * 规则层与表示层分离，前端通过 `Game` 抽象与后端互动；
  * 工厂模式统一创建不同棋类实例；
  * 抽象接口为后续扩展新棋类或替换前端提供了稳定支点。

在实现过程中，工作重点放在整体架构、接口定义和核心功能验证上，使得一个原本可能“一坨脚本”的程序演化为结构清晰、可扩展的多棋类对战平台。命令行与图形界面两个前端共用一套逻辑，也印证了“先把模型抽象好，再接不同表现层”的设计思路。

对于后续阶段，可以考虑的方向包括：

1. **进一步打磨 GUI**：例如增加最近一步高亮、落子提示、简单动画，或者在界面中展示提子数、当前得分等信息；
2. **完善规则细节**：如引入围棋的劫争处理、更精确的地盘计分，或在五子棋中加入禁手判定；
3. **加入 AI 对手或简单策略**：在 `Game` 之上实现一个自动落子模块，让玩家可以与简单 AI 对战；
4. **扩展新的棋类实现**：只需新增 `Game` 子类并在工厂中注册，即可无缝复用现有命令行与 GUI 前端。

这些工作都可以在现有架构的基础上增量开展，无需大规模重构。

