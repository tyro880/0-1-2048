#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
终端版2048游戏
使用Python 3.8+和colorama库开发
"""

# 导入标准库
import random
import os
import sys
import json
import math
import msvcrt
from typing import List, Optional, Tuple

# 导入第三方库
from colorama import init, Fore, Back, Style

# 初始化colorama，使其在Windows终端也能正常工作
init(autoreset=True)


class GameConfig:
    """游戏配置类，存储游戏的常量配置"""
    
    # 游戏区域大小
    GRID_SIZE = 4
    
    # 初始方块数量
    INITIAL_TILES = 2
    
    # 新生成方块的可能值及其概率
    TILE_VALUES = [2, 4]
    TILE_PROBABILITIES = [0.9, 0.1]
    
    # 最高分存储文件路径
    HIGH_SCORE_FILE = "high_score.json"
    
    # 游戏状态存储文件路径
    GAME_STATE_FILE = "game_state.json"
    
    # 每个格子的固定宽度（7个字符）
    TILE_WIDTH = 7
    
    # 颜色配置 - 16及以上使用渐变色方案
    # 渐变方向：红色系 -> 紫色系 -> 青色系 -> 蓝色系 -> 绿色系 -> 黄色系
    COLORS = {
        0: Back.BLACK,
        2: Back.LIGHTBLACK_EX,
        4: Back.LIGHTYELLOW_EX,
        8: Back.LIGHTRED_EX,
        16: Back.RED,
        32: Back.LIGHTMAGENTA_EX,
        64: Back.MAGENTA,
        128: Back.LIGHTCYAN_EX,
        256: Back.CYAN,
        512: Back.LIGHTBLUE_EX,
        1024: Back.BLUE,
        2048: Back.GREEN,
        4096: Back.LIGHTGREEN_EX,
        8192: Back.YELLOW,
    }
    
    # 文字颜色配置
    TEXT_COLORS = {
        0: Fore.WHITE,
        2: Fore.BLACK,
        4: Fore.BLACK,
        8: Fore.WHITE,
        16: Fore.WHITE,
        32: Fore.WHITE,
        64: Fore.WHITE,
        128: Fore.WHITE,
        256: Fore.WHITE,
        512: Fore.WHITE,
        1024: Fore.WHITE,
        2048: Fore.WHITE,
        4096: Fore.BLACK,
        8192: Fore.BLACK,
    }


class GameState:
    """游戏状态类，管理游戏的当前状态"""
    
    def __init__(self):
        """初始化游戏状态"""
        # 4x4的游戏网格，初始化为0（表示空）
        self.grid: List[List[int]] = [[0 for _ in range(GameConfig.GRID_SIZE)] 
                                       for _ in range(GameConfig.GRID_SIZE)]
        
        # 当前分数
        self.score: int = 0
        
        # 历史最高分
        self.high_score: int = 0
        
        # 用于撤销功能的历史状态栈
        self.history: List[Tuple[List[List[int]], int]] = []
        
        # 游戏是否已胜利（达到2048）
        self.has_won: bool = False
        
        # 游戏是否已结束
        self.is_game_over: bool = False


class ScoreManager:
    """分数管理器，处理分数的计算和持久化"""
    
    @staticmethod
    def load_high_score() -> int:
        """
        从文件加载最高分
        
        Returns:
            int: 历史最高分，如果文件不存在则返回0
        """
        try:
            # 检查文件是否存在
            if os.path.exists(GameConfig.HIGH_SCORE_FILE):
                # 打开并读取文件
                with open(GameConfig.HIGH_SCORE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 返回最高分，确保是整数
                    return int(data.get('high_score', 0))
            # 文件不存在时返回0
            return 0
        except (json.JSONDecodeError, IOError, ValueError):
            # 处理文件读取错误或格式错误
            return 0
    
    @staticmethod
    def save_high_score(score: int) -> bool:
        """
        保存最高分到文件
        
        Args:
            score: 要保存的分数
            
        Returns:
            bool: 保存是否成功
        """
        try:
            # 以写入模式打开文件
            with open(GameConfig.HIGH_SCORE_FILE, 'w', encoding='utf-8') as f:
                # 将分数写入JSON文件
                json.dump({'high_score': score}, f)
            return True
        except IOError:
            # 处理文件写入错误
            return False
    
    @staticmethod
    def update_high_score(current_score: int, high_score: int) -> Tuple[int, bool]:
        """
        更新最高分
        
        Args:
            current_score: 当前分数
            high_score: 当前记录的最高分
            
        Returns:
            Tuple[int, bool]: (新的最高分, 是否更新了最高分)
        """
        # 检查当前分数是否超过最高分
        if current_score > high_score:
            # 保存新的最高分
            ScoreManager.save_high_score(current_score)
            return current_score, True
        # 分数未超过最高分，返回原值
        return high_score, False


class GameStateManager:
    """游戏状态管理器，处理游戏状态的保存和加载"""
    
    @staticmethod
    def save_game_state(grid: List[List[int]], score: int, 
                        high_score: int, has_won: bool) -> bool:
        """
        保存游戏状态到文件
        
        Args:
            grid: 当前游戏网格
            score: 当前分数
            high_score: 最高分
            has_won: 是否已胜利
            
        Returns:
            bool: 保存是否成功
        """
        try:
            # 构建要保存的数据字典
            game_data = {
                'grid': grid,
                'score': score,
                'high_score': high_score,
                'has_won': has_won
            }
            
            # 以写入模式打开文件
            with open(GameConfig.GAME_STATE_FILE, 'w', encoding='utf-8') as f:
                # 将游戏状态写入JSON文件
                json.dump(game_data, f)
            return True
        except IOError:
            # 处理文件写入错误
            return False
    
    @staticmethod
    def load_game_state() -> Optional[dict]:
        """
        从文件加载游戏状态
        
        Returns:
            Optional[dict]: 游戏状态数据，如果文件不存在或读取失败则返回None
        """
        try:
            # 检查文件是否存在
            if os.path.exists(GameConfig.GAME_STATE_FILE):
                # 打开并读取文件
                with open(GameConfig.GAME_STATE_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 验证数据格式是否正确
                    if (isinstance(data.get('grid'), list) and 
                        len(data['grid']) == GameConfig.GRID_SIZE and
                        isinstance(data.get('score'), int) and
                        isinstance(data.get('high_score'), int)):
                        return data
            # 文件不存在或格式错误
            return None
        except (json.JSONDecodeError, IOError, ValueError):
            # 处理文件读取错误或格式错误
            return None
    
    @staticmethod
    def delete_saved_state() -> bool:
        """
        删除保存的游戏状态文件
        
        Returns:
            bool: 删除是否成功
        """
        try:
            # 检查文件是否存在
            if os.path.exists(GameConfig.GAME_STATE_FILE):
                # 删除文件
                os.remove(GameConfig.GAME_STATE_FILE)
            return True
        except IOError:
            # 处理文件删除错误
            return False


class GridManager:
    """网格管理器，处理游戏网格的操作"""
    
    @staticmethod
    def get_empty_cells(grid: List[List[int]]) -> List[Tuple[int, int]]:
        """
        获取所有空单元格的位置
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            List[Tuple[int, int]]: 空单元格的坐标列表 (行, 列)
        """
        empty_cells = []
        # 遍历所有行
        for i in range(GameConfig.GRID_SIZE):
            # 遍历所有列
            for j in range(GameConfig.GRID_SIZE):
                # 检查单元格是否为空（值为0）
                if grid[i][j] == 0:
                    # 添加空单元格坐标
                    empty_cells.append((i, j))
        return empty_cells
    
    @staticmethod
    def add_random_tile(grid: List[List[int]]) -> bool:
        """
        在随机空位置添加一个新方块
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            bool: 是否成功添加了方块（即是否有空位置）
        """
        # 获取所有空单元格
        empty_cells = GridManager.get_empty_cells(grid)
        
        # 检查是否有空单元格
        if not empty_cells:
            # 没有空单元格，无法添加新方块
            return False
        
        # 随机选择一个空单元格
        row, col = random.choice(empty_cells)
        
        # 根据概率选择新方块的值（2或4）
        value = random.choices(GameConfig.TILE_VALUES, 
                               weights=GameConfig.TILE_PROBABILITIES)[0]
        
        # 在选中位置放置新方块
        grid[row][col] = value
        
        return True
    
    @staticmethod
    def initialize_grid(grid: List[List[int]]) -> None:
        """
        初始化游戏网格，添加初始方块
        
        Args:
            grid: 要初始化的游戏网格
        """
        # 清空网格
        for i in range(GameConfig.GRID_SIZE):
            for j in range(GameConfig.GRID_SIZE):
                grid[i][j] = 0
        
        # 添加初始方块
        for _ in range(GameConfig.INITIAL_TILES):
            GridManager.add_random_tile(grid)
    
    @staticmethod
    def copy_grid(grid: List[List[int]]) -> List[List[int]]:
        """
        创建网格的深拷贝
        
        Args:
            grid: 要复制的游戏网格
            
        Returns:
            List[List[int]]: 网格的深拷贝
        """
        # 使用列表推导式创建深拷贝
        return [row[:] for row in grid]
    
    @staticmethod
    def grids_are_equal(grid1: List[List[int]], grid2: List[List[int]]) -> bool:
        """
        比较两个网格是否相同
        
        Args:
            grid1: 第一个网格
            grid2: 第二个网格
            
        Returns:
            bool: 两个网格是否相同
        """
        # 逐行比较
        for i in range(GameConfig.GRID_SIZE):
            if grid1[i] != grid2[i]:
                return False
        return True


class MoveLogic:
    """移动逻辑类，处理方块的移动和合并"""
    
    @staticmethod
    def compress(row: List[int]) -> Tuple[List[int], bool]:
        """
        将一行中的非零元素向左压缩（移除零）
        
        Args:
            row: 要压缩的行
            
        Returns:
            Tuple[List[int], bool]: (压缩后的行, 是否发生了移动)
        """
        # 过滤掉零元素
        non_zero = [num for num in row if num != 0]
        
        # 计算需要填充的零的数量
        zeros = [0] * (GameConfig.GRID_SIZE - len(non_zero))
        
        # 组合非零元素和零
        compressed = non_zero + zeros
        
        # 检查是否发生了移动
        moved = compressed != row
        
        return compressed, moved
    
    @staticmethod
    def merge(row: List[int]) -> Tuple[List[int], int]:
        """
        合并一行中相邻的相同数字
        
        Args:
            row: 要合并的行（应该是已压缩的）
            
        Returns:
            Tuple[List[int], int]: (合并后的行, 获得的分数)
        """
        score = 0
        merged = []
        i = 0
        
        # 遍历行中的元素
        while i < GameConfig.GRID_SIZE:
            # 检查是否有相邻的相同数字可以合并
            if (i + 1 < GameConfig.GRID_SIZE and 
                row[i] != 0 and 
                row[i] == row[i + 1]):
                # 合并两个相同的数字
                merged_value = row[i] * 2
                merged.append(merged_value)
                # 增加分数
                score += merged_value
                # 跳过下一个元素（已合并）
                i += 2
            else:
                # 不能合并，直接添加当前元素
                merged.append(row[i])
                i += 1
        
        # 填充零以保持行长度
        while len(merged) < GameConfig.GRID_SIZE:
            merged.append(0)
        
        return merged, score
    
    @staticmethod
    def move_left(grid: List[List[int]]) -> Tuple[List[List[int]], int, bool]:
        """
        向左移动所有方块
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            Tuple[List[List[int]], int, bool]: (新网格, 获得的分数, 是否发生了移动)
        """
        # 创建网格的深拷贝
        new_grid = GridManager.copy_grid(grid)
        total_score = 0
        moved = False
        
        # 处理每一行
        for i in range(GameConfig.GRID_SIZE):
            # 获取当前行
            row = new_grid[i]
            
            # 第一步：压缩（移除零）
            compressed, compressed_moved = MoveLogic.compress(row)
            
            # 第二步：合并相邻相同数字
            merged, score = MoveLogic.merge(compressed)
            
            # 第三步：再次压缩（合并后可能产生新的零）
            final, _ = MoveLogic.compress(merged)
            
            # 更新行
            new_grid[i] = final
            
            # 累加分数
            total_score += score
            
            # 检查是否发生了移动
            if compressed_moved or row != final:
                moved = True
        
        return new_grid, total_score, moved
    
    @staticmethod
    def reverse(row: List[int]) -> List[int]:
        """
        反转一行
        
        Args:
            row: 要反转的行
            
        Returns:
            List[int]: 反转后的行
        """
        return row[::-1]
    
    @staticmethod
    def transpose(grid: List[List[int]]) -> List[List[int]]:
        """
        转置网格（行列互换）
        
        Args:
            grid: 要转置的网格
            
        Returns:
            List[List[int]]: 转置后的网格
        """
        # 使用zip函数转置网格
        return [list(col) for col in zip(*grid)]
    
    @staticmethod
    def move_right(grid: List[List[int]]) -> Tuple[List[List[int]], int, bool]:
        """
        向右移动所有方块
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            Tuple[List[List[int]], int, bool]: (新网格, 获得的分数, 是否发生了移动)
        """
        # 创建网格的深拷贝
        new_grid = GridManager.copy_grid(grid)
        
        # 反转每一行，将向右移动转换为向左移动
        for i in range(GameConfig.GRID_SIZE):
            new_grid[i] = MoveLogic.reverse(new_grid[i])
        
        # 向左移动
        moved_grid, score, moved = MoveLogic.move_left(new_grid)
        
        # 再次反转每一行，恢复原始方向
        for i in range(GameConfig.GRID_SIZE):
            moved_grid[i] = MoveLogic.reverse(moved_grid[i])
        
        return moved_grid, score, moved
    
    @staticmethod
    def move_up(grid: List[List[int]]) -> Tuple[List[List[int]], int, bool]:
        """
        向上移动所有方块
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            Tuple[List[List[int]], int, bool]: (新网格, 获得的分数, 是否发生了移动)
        """
        # 转置网格，将向上移动转换为向左移动
        transposed = MoveLogic.transpose(grid)
        
        # 向左移动
        moved_grid, score, moved = MoveLogic.move_left(transposed)
        
        # 再次转置，恢复原始方向
        final_grid = MoveLogic.transpose(moved_grid)
        
        return final_grid, score, moved
    
    @staticmethod
    def move_down(grid: List[List[int]]) -> Tuple[List[List[int]], int, bool]:
        """
        向下移动所有方块
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            Tuple[List[List[int]], int, bool]: (新网格, 获得的分数, 是否发生了移动)
        """
        # 转置网格，将向下移动转换为向右移动
        transposed = MoveLogic.transpose(grid)
        
        # 向右移动
        moved_grid, score, moved = MoveLogic.move_right(transposed)
        
        # 再次转置，恢复原始方向
        final_grid = MoveLogic.transpose(moved_grid)
        
        return final_grid, score, moved


class GameOverChecker:
    """游戏结束检测器，检查游戏是否结束"""
    
    @staticmethod
    def can_move(grid: List[List[int]]) -> bool:
        """
        检查是否还可以移动
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            bool: 是否还可以移动
        """
        # 检查是否有空单元格
        if GridManager.get_empty_cells(grid):
            return True
        
        # 检查是否有相邻的相同数字可以合并
        for i in range(GameConfig.GRID_SIZE):
            for j in range(GameConfig.GRID_SIZE):
                current = grid[i][j]
                
                # 检查右边的单元格
                if j + 1 < GameConfig.GRID_SIZE:
                    if current == grid[i][j + 1]:
                        return True
                
                # 检查下边的单元格
                if i + 1 < GameConfig.GRID_SIZE:
                    if current == grid[i + 1][j]:
                        return True
        
        # 没有空单元格，也没有可以合并的相邻数字
        return False
    
    @staticmethod
    def has_won(grid: List[List[int]]) -> bool:
        """
        检查是否达到了2048（胜利条件）
        
        Args:
            grid: 当前游戏网格
            
        Returns:
            bool: 是否达到了2048
        """
        # 遍历所有单元格
        for i in range(GameConfig.GRID_SIZE):
            for j in range(GameConfig.GRID_SIZE):
                # 检查是否有单元格的值为2048
                if grid[i][j] == 2048:
                    return True
        return False


class UIRenderer:
    """UI渲染器，负责游戏界面的显示"""
    
    @staticmethod
    def clear_screen() -> None:
        """
        清除终端屏幕 - 使用ANSI转义序列实现更平滑的清屏效果
        """
        # 使用ANSI转义序列清屏并移动光标到左上角
        # 这比os.system('cls')更平滑，减少闪烁
        print('\033[H\033[J', end='')
        # 刷新输出，确保立即显示
        sys.stdout.flush()
    
    @staticmethod
    def get_tile_color(value: int) -> Tuple[str, str]:
        """
        获取方块的背景色和文字颜色
        对于超过8192的数字，使用循环渐变色方案
        
        Args:
            value: 方块的值
            
        Returns:
            Tuple[str, str]: (背景色, 文字颜色)
        """
        # 预定义的颜色序列，用于超过8192的数字
        # 实现循环渐变效果
        color_sequence = [
            (Back.RED, Fore.WHITE),
            (Back.LIGHTMAGENTA_EX, Fore.WHITE),
            (Back.MAGENTA, Fore.WHITE),
            (Back.LIGHTCYAN_EX, Fore.WHITE),
            (Back.CYAN, Fore.WHITE),
            (Back.LIGHTBLUE_EX, Fore.WHITE),
            (Back.BLUE, Fore.WHITE),
            (Back.GREEN, Fore.WHITE),
            (Back.LIGHTGREEN_EX, Fore.BLACK),
            (Back.YELLOW, Fore.BLACK),
        ]
        
        # 检查是否在预定义颜色中
        if value in GameConfig.COLORS:
            bg_color = GameConfig.COLORS[value]
            text_color = GameConfig.TEXT_COLORS[value]
        else:
            # 对于超过8192的数字，使用循环渐变色
            # 计算应该使用哪个颜色（基于2的幂次）
            power = int(math.log2(value)) if value > 0 else 0
            color_index = (power - 1) % len(color_sequence)
            bg_color, text_color = color_sequence[color_index]
        
        return bg_color, text_color
    
    @staticmethod
    def format_tile(value: int) -> str:
        """
        格式化方块显示 - 固定7字符宽度，数字居中
        
        Args:
            value: 方块的值
            
        Returns:
            str: 格式化后的方块字符串（7个字符，居中对齐）
        """
        # 如果值为0（空），显示7个空格
        if value == 0:
            return " " * GameConfig.TILE_WIDTH
        
        # 将数字转换为字符串
        value_str = str(value)
        
        # 使用字符串格式化确保居中对齐，固定7字符宽度
        # ^ 表示居中，7表示总宽度
        formatted = f"{value_str:^{GameConfig.TILE_WIDTH}}"
        
        return formatted
    
    @staticmethod
    def render_grid(grid: List[List[int]]) -> None:
        """
        渲染游戏网格 - 严格的4x4网格对齐，每个格子7字符宽度
        
        Args:
            grid: 当前游戏网格
        """
        # 计算边框线：每个格子7字符 + 两边的|，共4个格子
        # 格式：+-------+-------+-------+-------+
        border_line = "+" + ("-" * GameConfig.TILE_WIDTH + "+") * GameConfig.GRID_SIZE
        
        # 打印网格顶部边框
        print(border_line)
        
        # 遍历每一行
        for i in range(GameConfig.GRID_SIZE):
            # 打印行的内容
            print("|", end="")
            
            # 遍历每一列
            for j in range(GameConfig.GRID_SIZE):
                value = grid[i][j]
                
                # 获取颜色
                bg_color, text_color = UIRenderer.get_tile_color(value)
                
                # 格式化方块（固定7字符，居中）
                formatted = UIRenderer.format_tile(value)
                
                # 打印带颜色的方块
                # 注意：颜色代码不影响实际显示宽度，因为它们是ANSI转义序列
                print(f"{bg_color}{text_color}{formatted}{Style.RESET_ALL}|", end="")
            
            # 换行
            print()
            
            # 打印行的下边框
            print(border_line)
    
    @staticmethod
    def render_score(score: int, high_score: int) -> None:
        """
        渲染分数显示
        
        Args:
            score: 当前分数
            high_score: 最高分
        """
        print(f"\n{Fore.CYAN}当前分数: {Fore.YELLOW}{score}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}最高分: {Fore.YELLOW}{high_score}{Style.RESET_ALL}")
        print()
    
    @staticmethod
    def render_controls() -> None:
        """
        渲染控制说明
        """
        print(f"{Fore.GREEN}操作说明:{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}W{Style.RESET_ALL} - 向上移动")
        print(f"  {Fore.YELLOW}S{Style.RESET_ALL} - 向下移动")
        print(f"  {Fore.YELLOW}A{Style.RESET_ALL} - 向左移动")
        print(f"  {Fore.YELLOW}D{Style.RESET_ALL} - 向右移动")
        print(f"  {Fore.YELLOW}Z{Style.RESET_ALL} - 撤销上一步")
        print(f"  {Fore.YELLOW}Q{Style.RESET_ALL} - 退出游戏")
        print()
    
    @staticmethod
    def render_game_over() -> None:
        """
        渲染游戏结束界面
        """
        print(f"\n{Fore.RED}{'='*40}{Style.RESET_ALL}")
        print(f"{Fore.RED}{' '*10}游戏结束！{' '*10}{Style.RESET_ALL}")
        print(f"{Fore.RED}{'='*40}{Style.RESET_ALL}")
        print()
    
    @staticmethod
    def render_victory() -> None:
        """
        渲染胜利界面
        """
        print(f"\n{Fore.GREEN}{'='*40}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{' '*8}恭喜！你赢了！{' '*8}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{' '*5}你达到了2048！{' '*5}{Style.RESET_ALL}")
        print(f"{Fore.GREEN}{'='*40}{Style.RESET_ALL}")
        print()
    
    @staticmethod
    def render_menu() -> None:
        """
        渲染游戏结束后的菜单
        """
        print(f"{Fore.CYAN}请选择:{Style.RESET_ALL}")
        print(f"  {Fore.YELLOW}1{Style.RESET_ALL} - 继续游戏")
        print(f"  {Fore.YELLOW}2{Style.RESET_ALL} - 重新开始")
        print(f"  {Fore.YELLOW}3{Style.RESET_ALL} - 退出游戏")
        print()


class InputHandler:
    """输入处理器，处理键盘输入"""
    
    @staticmethod
    def get_key() -> str:
        """
        获取键盘输入
        
        Returns:
            str: 按键的字符表示
        """
        try:
            # 使用msvcrt获取键盘输入（Windows专用）
            key = msvcrt.getch()
            
            # 处理特殊键（如方向键）
            if key == b'\xe0':  # 特殊键前缀
                key = msvcrt.getch()
                # 映射方向键
                if key == b'H':  # 上箭头
                    return 'w'
                elif key == b'P':  # 下箭头
                    return 's'
                elif key == b'K':  # 左箭头
                    return 'a'
                elif key == b'M':  # 右箭头
                    return 'd'
            
            # 转换为小写并解码
            return key.decode('utf-8').lower()
        
        except Exception:
            # 处理输入错误
            return ''
    
    @staticmethod
    def get_menu_choice() -> str:
        """
        获取菜单选择
        
        Returns:
            str: 用户选择的选项
        """
        while True:
            choice = InputHandler.get_key()
            
            # 检查是否是有效选项
            if choice in ['1', '2', '3']:
                return choice
            
            # 忽略无效输入


class Game2048:
    """2048游戏主类"""
    
    def __init__(self):
        """初始化游戏"""
        # 创建游戏状态
        self.state = GameState()
        
        # 初始化游戏
        self._initialize_game()
    
    def _initialize_game(self) -> None:
        """
        初始化游戏
        """
        # 尝试加载保存的游戏状态
        saved_state = GameStateManager.load_game_state()
        
        if saved_state:
            # 恢复保存的游戏状态
            self.state.grid = saved_state['grid']
            self.state.score = saved_state['score']
            self.state.high_score = saved_state['high_score']
            self.state.has_won = saved_state.get('has_won', False)
        else:
            # 初始化新游戏
            GridManager.initialize_grid(self.state.grid)
            # 加载最高分
            self.state.high_score = ScoreManager.load_high_score()
    
    def _save_state_for_undo(self) -> None:
        """
        保存当前状态用于撤销
        """
        # 创建网格的深拷贝
        grid_copy = GridManager.copy_grid(self.state.grid)
        
        # 将状态添加到历史栈
        self.state.history.append((grid_copy, self.state.score))
        
        # 限制历史记录的大小（最多保存10步）
        if len(self.state.history) > 10:
            self.state.history.pop(0)
    
    def undo(self) -> bool:
        """
        撤销上一步操作
        
        Returns:
            bool: 是否成功撤销
        """
        # 检查是否有历史记录
        if not self.state.history:
            return False
        
        # 从历史栈中弹出上一个状态
        previous_grid, previous_score = self.state.history.pop()
        
        # 恢复状态
        self.state.grid = previous_grid
        self.state.score = previous_score
        
        return True
    
    def move(self, direction: str) -> bool:
        """
        根据方向移动方块
        
        Args:
            direction: 移动方向 ('w', 'a', 's', 'd')
            
        Returns:
            bool: 是否发生了移动
        """
        # 保存当前状态用于撤销
        self._save_state_for_undo()
        
        # 根据方向选择移动函数
        if direction == 'w':
            new_grid, score, moved = MoveLogic.move_up(self.state.grid)
        elif direction == 's':
            new_grid, score, moved = MoveLogic.move_down(self.state.grid)
        elif direction == 'a':
            new_grid, score, moved = MoveLogic.move_left(self.state.grid)
        elif direction == 'd':
            new_grid, score, moved = MoveLogic.move_right(self.state.grid)
        else:
            # 无效方向
            # 移除刚才保存的状态（因为没有实际移动）
            if self.state.history:
                self.state.history.pop()
            return False
        
        # 检查是否发生了移动
        if moved:
            # 更新网格
            self.state.grid = new_grid
            
            # 更新分数
            self.state.score += score
            
            # 更新最高分
            self.state.high_score, _ = ScoreManager.update_high_score(
                self.state.score, self.state.high_score
            )
            
            # 添加新的随机方块
            GridManager.add_random_tile(self.state.grid)
            
            # 检查是否达到2048
            if not self.state.has_won and GameOverChecker.has_won(self.state.grid):
                self.state.has_won = True
            
            # 保存游戏状态
            GameStateManager.save_game_state(
                self.state.grid, self.state.score, 
                self.state.high_score, self.state.has_won
            )
        
        else:
            # 没有发生移动，移除刚才保存的状态
            if self.state.history:
                self.state.history.pop()
        
        return moved
    
    def check_game_over(self) -> bool:
        """
        检查游戏是否结束
        
        Returns:
            bool: 游戏是否结束
        """
        # 检查是否还可以移动
        if not GameOverChecker.can_move(self.state.grid):
            self.state.is_game_over = True
            # 删除保存的游戏状态
            GameStateManager.delete_saved_state()
            return True
        return False
    
    def restart(self) -> None:
        """
        重新开始游戏
        """
        # 重置游戏状态
        self.state.score = 0
        self.state.history = []
        self.state.has_won = False
        self.state.is_game_over = False
        
        # 重新初始化网格
        GridManager.initialize_grid(self.state.grid)
        
        # 删除保存的游戏状态
        GameStateManager.delete_saved_state()
    
    def render(self) -> None:
        """
        渲染游戏界面
        """
        # 清除屏幕
        UIRenderer.clear_screen()
        
        # 打印游戏标题
        print(f"\n{Fore.MAGENTA}{'='*40}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{' '*12}2048 游戏{' '*12}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'='*40}{Style.RESET_ALL}")
        
        # 渲染分数
        UIRenderer.render_score(self.state.score, self.state.high_score)
        
        # 渲染网格
        UIRenderer.render_grid(self.state.grid)
        
        # 渲染控制说明
        UIRenderer.render_controls()
        
        # 如果已胜利，显示胜利提示
        if self.state.has_won:
            UIRenderer.render_victory()
    
    def play(self) -> None:
        """
        开始游戏循环
        """
        # 渲染初始界面
        self.render()
        
        # 游戏主循环
        while True:
            # 获取键盘输入
            key = InputHandler.get_key()
            
            # 处理输入
            if key in ['w', 'a', 's', 'd']:
                # 移动方块
                moved = self.move(key)
                
                # 重新渲染界面
                self.render()
                
                # 检查游戏是否结束
                if self.check_game_over():
                    # 显示游戏结束界面
                    UIRenderer.render_game_over()
                    
                    # 显示菜单
                    UIRenderer.render_menu()
                    
                    # 获取用户选择
                    choice = InputHandler.get_menu_choice()
                    
                    if choice == '1':
                        # 继续游戏（实际上游戏已经结束，这里重新开始）
                        self.restart()
                        self.render()
                    elif choice == '2':
                        # 重新开始
                        self.restart()
                        self.render()
                    elif choice == '3':
                        # 退出游戏
                        print(f"{Fore.CYAN}感谢游玩！再见！{Style.RESET_ALL}")
                        break
            
            elif key == 'z':
                # 撤销操作
                if self.undo():
                    self.render()
                    print(f"{Fore.GREEN}已撤销上一步操作{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}没有可撤销的操作{Style.RESET_ALL}")
            
            elif key == 'q':
                # 退出游戏
                print(f"\n{Fore.CYAN}感谢游玩！再见！{Style.RESET_ALL}")
                break


def main():
    """
    主函数，程序入口
    """
    try:
        # 创建游戏实例
        game = Game2048()
        
        # 开始游戏
        game.play()
    
    except KeyboardInterrupt:
        # 处理Ctrl+C中断
        print(f"\n\n{Fore.YELLOW}游戏已中断{Style.RESET_ALL}")
    
    except Exception as e:
        # 处理其他异常
        print(f"\n\n{Fore.RED}发生错误: {e}{Style.RESET_ALL}")
        # 打印异常信息用于调试
        import traceback
        traceback.print_exc()


# 程序入口
if __name__ == "__main__":
    main()
