# -*- coding: utf-8 -*-

import numpy as np
import random



class Simulator:
    def __init__(self, seed, star3num, max_round):
        random.seed(seed)
        self.maxC = 15 - star3num  # 格子
        self.kind_of_num = 13 - star3num  # 种类
        self.coin = 0
        self.rounds = 0
        self.star = np.zeros((3, self.kind_of_num))
        self.have_CaiGouZhuanYuan = 0  # 金采购
        self.p = 0.40
        self.max_rounds = max_round

    def get_total_cards(self):
        return np.sum(self.star)

    # 合成
    def synthesize_card(self):

        for card_type in range(1, self.kind_of_num):
            while self.star[0][card_type] >= 3:
                self.star[0][card_type] -= 3
                self.star[1][card_type] += 1
                self.star[0][0] += 1
                # print(f"合成2星[{card_type}]成功,奖励[0]")

            if self.star[1][card_type] >= 3:
                self.star[1][card_type] -= 3
                self.star[2][card_type] += 1
                # print(f"合成3星[{card_type}]成功")

        while self.star[0][0] >= 3:
            self.star[0][0] -= 3
            self.star[1][0] += 1
            self.star[0][0] += 1
            # print(f"合成2星[0]成功,奖励[0]")

        if self.star[1][0] >= 3:
            self.star[1][0] -= 3
            self.star[2][0] += 1
            # print(f"合成3星[0]成功")

    # 计算队伍价值
    def calculate_total_coin(self):
        sum = 0
        for i in range(self.kind_of_num):
            sum += int(self.star[1][i]) * 5 + int(self.star[2][i]) * 17 + int(self.star[0][i]) * 2
        return sum

    def calculate_weights(self):
        weights = []
        for i in range(self.kind_of_num):
            remaining = 9
            for j in range(3):
                remaining -= self.star[j][i] * (3 ** j)
            weights.append(max(0, remaining))
        return weights

    def strategy(self, pool):
        # 等价于买商店所有卡然后合成，再卖掉非对子直到卡牌上限
        pool_count = {}
        for card in pool:
            pool_count[card] = pool_count.get(card, 0) + 1

        for card_type, count in list(pool_count.items()):
            self.star[0][card_type] += count
            self.coin -= count * 2

        self.synthesize_card()

        # 三星砂金合了就卖
        if self.star[2][0] > 0:
            self.coin += int(self.star[2][0]) * 17
            self.star[2][0] = 0



        x = self.get_total_cards() - self.maxC

        for i in range(1, self.kind_of_num):
            if x <= 0:
                break
            while self.star[2][i] > 0 and x > 0:
                self.coin += int(self.star[2][i]) * 17
                self.star[2][i] -= 1
                x -= 1


        for i in range(1, self.kind_of_num):
            if x <= 0:
                break
            while self.star[1][i] > 0 and x > 0:
                self.coin += int(self.star[1][i]) * 5
                self.star[1][i] -= 1
                x -= 1



        for i in range(1, self.kind_of_num):
            if x <= 0:
                break
            if self.star[0][i] == 1:
                self.star[0][i] -= 1
                self.coin += 2
                x -= 1

        if x > 0:
            for i in range(1, self.kind_of_num):
                if x <= 0:
                    break
                if self.star[0][i] > 0:
                    self.star[0][i] -= 1
                    self.coin += 2
                    x -= 1


            while True:
                if x <= 0:
                    break
                if self.star[0][0] > 0:
                    self.star[0][0] -= 1
                    self.coin += 2
                    x -= 1

        if self.get_total_cards()-self.maxC >0:
            print("error!!!")

    def one_step(self):
        self.coin -= 1

        pool = []
        weights = self.calculate_weights()
        total_weight = sum(weights)

        if total_weight <= 0:
            print("no card")
            return

        pp = self.p
        if self.have_CaiGouZhuanYuan and self.rounds % 7 == 0:
            pp = 1
        for _ in range(5):
            if random.random() < pp and total_weight > 0:
                selected = random.choices(range(self.kind_of_num), weights=weights)[0]
                pool.append(selected)

        self.strategy(pool)

    def count3star(self):
        return np.sum(self.star[2])

    def start(self):

        # while coin+calculate_total_coin() < 50 and rounds < 100000:
        #     rounds += 1
        #
        #     one_step()
        #     round_coin.append(coin+calculate_total_coin())

        round_coin = [self.coin]
        while self.rounds < self.max_rounds:
            self.rounds += 1
            self.one_step()
            round_coin.append(self.coin)



        print("finish")
        return round_coin




