#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
游戏配置模块
存储游戏的所有常量配置
"""

# 导入第三方库
from colorama import Fore, Back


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
