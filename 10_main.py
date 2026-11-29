import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from tensorflow.keras import layers, models, optimizers, Sequential
from sklearn.metrics import accuracy_score
from tensorflow.keras.utils import to_categorical
from sklearn.preprocessing import LabelEncoder
from keras import optimizers # 导入优化器
from keras.regularizers import l2
from tensorflow.keras.layers import Dense, Conv1D, Input, Reshape, Permute, Add, Flatten, BatchNormalization, Activation, Dropout
import matplotlib.pyplot as plt
import csv
import ast

#  忽略弹出的warnings
import warnings
warnings.filterwarnings('ignore')

#模块三：函数data_list_to_csv()：将列表中元素（每一个明文数据）存储到本地csv表格中
def data_list_to_csv(data_list, filename):
    with open(filename, mode ='w',newline='') as file:
        writer = csv.writer(file)
        for item in data_list:
            writer.writerow(item)

#模块五：从本地候选密钥K_7_list.csv表格中正确读取秘钥
def read_Key_csv(filename, i, j):
    """
    从 CSV 文件（100行×100列）中读取第 i 行、第 j 列的单元格，
    将其内容解析为列表（候选密钥）并返回。
    索引 i 和 j 从 0 开始。
    """
    with open(filename, mode='r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        # 逐行读取，直到第 i 行
        for row_idx, row in enumerate(csv_reader):
            if row_idx == i:
                # 取第 j 列
                cell_str = row[j].strip()
                # 解析为列表
                key_list = ast.literal_eval(cell_str)
                return key_list
    # 如果越界，可以抛出异常或返回 None
    raise IndexError(f"索引 ({i}, {j}) 超出文件范围")


#加载模型
ResNet_model = models.load_model('resnet_6r_model.h5')
#模型预测
#每组实验共计100个第七轮候选轮密钥，其中包含1个真实轮密钥
score_list = []  #用于存储每个候选密钥分值
results = []    # 初始化一个空列表来存储最终结果
for i in range(100):
    #加载代预测数据集，从本地读取
    filename = f"X_data_bin_diff_{i + 1}.csv"
    df = pd.read_csv(filename, header=None)  # 读取无标题行，需要加header = None

    X = df.iloc[:, 0:384].values  # 读取特征列
    X_size = int(X.shape[0])
    X = X.reshape((X_size, 32, 12))
    probs = ResNet_model.predict(X)
    #print(f"第{i+1}个候选轮密钥预测概率:",probs.flatten())
    print(f"第{i + 1}个候选轮密钥预测完毕")
    #score_1 = 0
    #score_2 = 0
    score = 0
    '''
    for j in range(len(probs)):
        score_1 += np.log(probs[j]/(1-probs[j]))
        score_2 += probs[j]
    '''
    probs = np.clip(probs, 1e-7, 1 - 1e-7)
    score = np.sum(np.log(probs / (1 - probs)))
    score_list.append(score)
    #score_3 = np.sum(np.log(probs / (1 - probs)))
    #print(f"第{i + 1}个候选轮密钥分值：",score_1)
    #print(f"第{i + 1}个候选轮密钥分值：",score_2)
    key = read_Key_csv("K_7_list.csv", 0, i)  # 从本地候选密钥K_7_list.csv表格中正确读取秘钥
    #print(f"第{i+1}个候选轮密钥{key}分值：",score)

# 打印原始数据
print("原始数据：", score_list)
# 将索引和值配对
indexed_score_list = list(enumerate(score_list))
# 按值降序排序
sorted_score_list = sorted(indexed_score_list, key=lambda x: x[1], reverse=True)
# 打印排序后的列表（调试用）
#print("排序后（索引, 值）：", sorted_score_list)

#每次实验真实密钥
k_th = read_Key_csv("K_7_list.csv", 0, 0)
k_th_hex = '0x' + ''.join(f'{x:x}' for x in k_th)
print(f"正确密钥：{k_th_hex}")
# 输出排名和对应的原始索引
print("\n最终排名：")
for rank, (idx, value) in enumerate(sorted_score_list, start=1):
    # 从本地候选密钥K_7_list.csv表格中正确读取秘钥
    key = read_Key_csv("K_7_list.csv", 0, idx)
    # 将十进制转换为十六进制
    key_hex = '0x' + ''.join(f'{x:x}' for x in key)
    print(f"排名第{rank}为索引{idx} (分值: {value}),对应密钥为{key_hex}")

    # 将 rank, idx, value 保存到本地csv表格
    results.append([rank, idx, value, key_hex])
    data_list_to_csv(results, f'sorted_score_list_{1}.csv')
