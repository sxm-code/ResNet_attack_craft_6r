import pandas as pd
import numpy as np

for k in range(100):
    filename = f"C_list_merge_{k+1}.csv"
    # 读取 CSV（假设无表头，每行64个半字节）
    df = pd.read_csv(filename, header=None)
    arr = df.values.astype(np.uint8)           # 形状 (行数, 64)

    # 向量化生成每位二进制：右移 [3,2,1,0] 并取最低位，展开为 256 列
    bits = ((arr[:, :, None] >> np.array([3,2,1,0], dtype=np.uint8)) & 1).reshape(arr.shape[0], -1)

    # 保存结果（保留原索引）
    result_df = pd.DataFrame(bits, index=df.index, columns=range(256))
    result_df.to_csv(f'X_data_bin_{k+1}.csv', header=False, index=False)

    print(f'第{k+1}个列表已转换。')