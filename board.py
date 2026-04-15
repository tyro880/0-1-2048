#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏板模块
包含游戏核心逻辑：网格管理、移动逻辑、游戏结束检测
"""

# 导入标准库
import random
import math
from typing import List, Tuple, Optional

# 导入本地模块
from game_config import GameConfig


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
