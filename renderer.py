#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI渲染模块
负责游戏界面的终端显示
"""

# 导入标准库
import sys
import math
from typing import List, Tuple

# 导入第三方库
from colorama import Fore, Back, Style

# 导入本地模块
from game_config import GameConfig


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
