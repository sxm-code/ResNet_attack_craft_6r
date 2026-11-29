import pandas as pd

for i in range(100):
    filename_1 = f"C_d_list_{i+1}.csv"
    filename_2 = f"C_d_list_diff_{i+1}.csv"
    filename_3 = f"C_s_list_{i+1}.csv"
    filename_4 = f"C_s_list_diff_{i+1}.csv"

    df1 = pd.read_csv(filename_1, header=None)
    df2 = pd.read_csv(filename_2, header=None)
    df3 = pd.read_csv(filename_3, header=None)
    df4 = pd.read_csv(filename_4, header=None)

    # 合并四个数据框（按列拼接）
    merged_df = pd.concat([df1, df2, df3, df4], axis=1)

    # 保存合并后的文件
    merged_df.to_csv(f'C_list_merge_{i+1}.csv', index=False, header=False)

    # 可选：释放内存或输出提示
    print(f'第{i+1}个样本数据已合并。')