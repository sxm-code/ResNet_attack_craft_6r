import pandas as pd
import numpy as np


for k in range(100):
	filename = f"X_data_bin_{k+1}.csv"
	# 读取CSV文件
	df = pd.read_csv(filename, header=None)
	# 创建列切片
	A = df.iloc[:, :64]      # 原始0-63列
	B = df.iloc[:, 64:128]   # 原始64-127列
	C = df.iloc[:, 128:192]  # 原始128-191列
	D = df.iloc[:, 192:256]  # 原始192-255列

	# 通过向量化操作生成新列
	E = pd.DataFrame(A.values ^ B.values, columns=range(256, 320))  # 异或结果256-319
	F = pd.DataFrame(C.values ^ D.values, columns=range(320, 384))  # 异或结果320-383

	# 使用concat一次性合并所有新列
	new_df = pd.concat([
	    df.iloc[:, :256],          # 原始列 (0-255)
	    E,           # 新增列256-319
	    F           # 新增列320-383
	    ], axis=1)

	# 保存到新的CSV文件
	new_df.to_csv(f'X_data_bin_diff_{k+1}.csv', index=False, header=False)
	print(f'第{k+1}个列表已转换。')