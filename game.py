#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
终端版2048游戏 - 主入口文件
使用Python 3.8+和colorama库开发
"""

# 导入标准库
import traceback

# 导入第三方库
from colorama import init, Fore, Style

# 初始化colorama，使其在Windows终端也能正常工作
init(autoreset=True)

# 导入本地模块
from game_config import GameConfig
from board import GameState, GridManager, MoveLogic, GameOverChecker
from renderer import UIRenderer
from score_manager import ScoreManager, GameStateManager
from input_handler import InputHandler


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
        traceback.print_exc()


# 程序入口
if __name__ == "__main__":
    main()
