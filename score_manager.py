#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分数管理模块
处理分数的计算和持久化存储
"""

# 导入标准库
import os
import json
from typing import Tuple

# 导入本地模块
from game_config import GameConfig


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
    def save_game_state(grid: list, score: int, 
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
    def load_game_state() -> dict or None:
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
