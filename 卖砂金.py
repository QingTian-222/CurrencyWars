# -*- coding: utf-8 -*-
import time
import numpy as np
import random
import matplotlib.pyplot as plt
import pandas as pd
from warSim import Simulator
from collections import Counter

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False




def start_multiple_seed(times, star3num, window_size=300, round=10000):


    all_results = {}

    # 对每个种子运行模拟
    for i in range(times):
        seed = 115 + i * 51123
        sim = Simulator(seed, star3num, max_round=round)
        round_coin = sim.start()
        all_results[i] = round_coin

    print(f"统计信息 (三星数量={star3num}):")

    final_values = []
    for idx in range(times):
        final_coin = all_results[idx][-1]
        final_values.append(final_coin)

    print(f"平均最终金币: {np.mean(final_values):.2f}")
    print(f"最高最终金币: {np.max(final_values)}")
    print(f"最低最终金币: {np.min(final_values)}")
    print(f"标准差: {np.std(final_values):.2f}")

    final_round = []
    for idx in range(times):
        _round = len(all_results[idx])
        final_round.append(_round)

    print(f"平均回合: {np.mean(final_round):.2f}")
    print(f"中位数回合数: {np.median(final_round):.2f}")

    print(f"最高回合: {np.max(final_round)}")
    print(f"最低回合: {np.min(final_round)}")
    print(f"标准差: {np.std(final_round):.2f}")
    # 绘制图形
    plt.figure(figsize=(14, 8))

    # 定义颜色映射
    colors = plt.cm.Spectral(np.linspace(0, 1, times))


    for idx in range(times):
        round_coin = all_results[idx]

        # 计算移动平均
        round_coin_array = np.array(round_coin)
        moving_avg = np.convolve(round_coin_array,
                                 np.ones(window_size) / window_size,
                                 mode='valid')


        plt.plot(range(len(round_coin)),
                 round_coin,
                 color=colors[idx],
                 linewidth=0.8,
                 alpha=0.3)


        plt.plot(range(window_size - 1, len(round_coin)),
                 moving_avg,
                 color=colors[idx],
                 linewidth=2,
                 alpha=0.9)

    plt.xlabel('Round', fontsize=14)
    plt.ylabel('Coin', fontsize=14)
    plt.title(f'{times}次模拟结果对比 (三星数量={star3num}, MA窗口={window_size})', fontsize=16)
    plt.grid(True, alpha=0.3)


    plt.tight_layout()
    plt.show()


import multiprocessing as mp

def run_one_config(args):
    seed, s3 = args
    sim = Simulator(seed, s3, 20000)
    return s3, sim.start()


def start_multiple_star3num(seed, star3num_values, window_size=10 , round=10000):

    with mp.Pool(processes=mp.cpu_count()) as pool:
        results = pool.map(run_one_config, [(seed, s3, round) for s3 in star3num_values])

    all_results = {s3: round_coin for s3, round_coin in results}

    plt.figure(figsize=(14, 8))
    tab20 = plt.cm.get_cmap('tab20')

    config_data = []

    for idx, star3num in enumerate(star3num_values):

        if star3num in all_results:
            round_coin = all_results[star3num]
            final_value = round_coin[-1] if round_coin else 0

            color = tab20(idx % 20)
            config_data.append({
                'star3num': star3num,
                'round_coin': round_coin,
                'final_value': final_value,
                'color': color,
                'idx': idx
            })

    config_data.sort(key=lambda x: x['final_value'], reverse=True)

    for config in config_data:
        star3num = config['star3num']
        round_coin = config['round_coin']
        color = config['color']

        plt.plot(range(len(round_coin)),
                 round_coin,
                 color=color,
                 linewidth=0.8,
                 alpha=0.3)

        if len(round_coin) >= window_size:
            moving_avg = np.convolve(round_coin,
                                     np.ones(window_size) / window_size,
                                     mode='valid')

            plt.plot(range(window_size - 1, len(round_coin)),
                     moving_avg,
                     color=color,
                     linewidth=2.5,
                     alpha=0.9,
                     label=f'三星数量={star3num} (最终值={config["final_value"]:.0f})')


    if 0 in all_results:
        x0 = len(all_results[0]) - 1
        y0 = all_results[0][-1]
        plt.xlim(0, x0 * 1.05)
        plt.ylim(-60, y0*2)

    plt.xlabel('Round', fontsize=14)
    plt.ylabel('Coin', fontsize=14)
    plt.title(f'三星数量和赚钱效率（seed={seed}）', fontsize=14)
    plt.grid(True, alpha=0.3)


    plt.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig(f'star3num_simulation_{seed}.png', dpi=300, bbox_inches='tight')
    plt.show()


def run_single_simulation(args):
    i, round_num = args
    seed = 115 + i * 51123 + int(time.time() % 1000000)
    sim = Simulator(seed, 0, max_round=round_num)
    round_coin = sim.start()
    return abs(min(round_coin))


def getAverageMinParallel(bs=20, round=2000, times=300):
    start_time = time.time()

    print(f"进程数: {mp.cpu_count()}")

    with mp.Pool(processes=mp.cpu_count()) as pool:
        args_list = [(i, round) for i in range(times)]
        abs_min_values = pool.map(run_single_simulation, args_list)

    end_time = time.time()
    print(f"模拟完成，耗时: {end_time - start_time:.2f} 秒")

    mean_value = np.mean(abs_min_values)
    percentile_90 = np.percentile(abs_min_values, 90)

    plt.figure(figsize=(14, 8))


    bins = min(bs, len(set(abs_min_values)))
    plt.hist(abs_min_values, bins=bins, alpha=0.7,
                    color='skyblue', edgecolor='black',
                    density=False, rwidth=0.85)


    plt.axvline(x=mean_value, color='red', linestyle='--', linewidth=2,
                label=f'平均值: {mean_value:.2f}')
    plt.axvline(x=percentile_90, color='green', linestyle='--', linewidth=2,
                label=f'90分位点: {percentile_90:.2f}')

    plt.xlabel('启动资金', fontsize=12)
    plt.ylabel('频数', fontsize=12)
    plt.title(f'启动资金频率分布 (times={times}, round={round})', fontsize=14)
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    stats_text = f'总样本数: {times}\n'
    stats_text += f'模拟耗时: {end_time - start_time:.2f}s\n\n'
    stats_text += f'平均值: {mean_value:.2f}\n'
    stats_text += f'标准差: {np.std(abs_min_values):.2f}\n'
    stats_text += f'最小值: {min(abs_min_values)}\n'
    stats_text += f'最大值: {max(abs_min_values)}\n'
    stats_text += f'中位数: {np.median(abs_min_values):.2f}\n\n'
    stats_text += f'90分位点: {percentile_90:.2f}\n'

    plt.text(0.99, 0.90, stats_text,
             transform=plt.gca().transAxes,
             verticalalignment='top',
             horizontalalignment='right',
             fontsize=10,
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # 三星数量和效率的关系
    # start_multiple_star3num(1919810, [0,1,2,3,4,5,6,7,8,9,10,11,12],10)

    # 相同三星数量下的统计学特征
    # start_multiple_seed(100, 0,10,100)

    getAverageMinParallel(times=30000, round=2000)