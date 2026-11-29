import random
import csv
import ast


# 给定参数（已定义）
S = [0xc, 0xa, 0xd, 0x3, 0xe, 0xb, 0xf, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6]
P = [0xf, 0xc, 0xd, 0xe, 0xa, 0x9, 0x8, 0xb, 0x6, 0x5, 0x4, 0x7, 0x1, 0x2, 0x3, 0x0]
Q = [0xc, 0xa, 0xf, 0x5, 0xe, 0x8, 0x9, 0x2, 0xb, 0x3, 0x7, 0x4, 0x6, 0x0, 0x1, 0xd]
RC3 = [0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4,
       0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5]
RC4 = [0x1, 0x8, 0x4, 0x2, 0x9, 0xc, 0x6, 0xb, 0x5, 0xa, 0xd, 0xe, 0xf, 0x7, 0x3, 0x1,
       0x8, 0x4, 0x2, 0x9, 0xc, 0x6, 0xb, 0x5, 0xa, 0xd, 0xe, 0xf, 0x7, 0x3, 0x1, 0x8]

'''
# 主密钥和Tweak（示例）
Key = [[0x2, 0x7, 0xa, 0x6, 0x7, 0x8, 0x1, 0xa, 0x4, 0x3, 0xf, 0x3, 0x6, 0x4, 0xb, 0xc],
       [0x9, 0x1, 0x6, 0x7, 0x0, 0x8, 0xd, 0x5, 0xf, 0xb, 0xb, 0x5, 0xa, 0xe, 0xf, 0xe]]
'''
Tweak = [0x5, 0x4, 0xc, 0xd, 0x9, 0x4, 0xf, 0xf, 0xd, 0x0, 0x6, 0x7, 0x0, 0xa, 0x5, 0x8]

# 预先计算逆S盒
S_inv = [0] * 16
for j, s in enumerate(S):
    S_inv[s] = j

def Sbox(state):
    """
    对状态进行S盒变换（正向）。
    参数:
        state: list of 16 integers，每个元素为0~15的半字节
    返回:
        list of 16 integers，S盒输出
    """
    return [S[x] for x in state]

def Sbox_inv(state):
    """
    对状态进行逆S盒变换。
    参数:
        state: list of 16 integers
    返回:
        list of 16 integers，逆S盒输出
    """
    return [S_inv[x] for x in state]

#模块一：函数decrypt_one_round()，解密一轮函数
def decrypt_one_round(Stt, r, key):
    """
    对状态 Stt 进行一轮解密（对应加密的第 r 轮）。
    参数：
        Stt : list of 16 ints，当前状态（半字节值）
        r   : int，轮数（0~31）
        key : list of 16 ints，当前轮密钥（即 TK[r % 4]）
    返回：
        list of 16 ints，解密后的状态
    依赖全局变量：S_inv, P, RC4, RC3
    """
    # 1. 逆S盒
    temp = [S_inv[x] for x in Stt]
    # 2. 逆置换（使用P表，CRAFT置换自逆）
    temp2 = [0] * 16
    for j in range(16):
        temp2[j] = temp[P[j]]
    # 3. 逆加Tweakey
    for j in range(16):
        temp2[j] ^= key[j]
    # 4. 逆加常数（仅影响位置4和5）
    temp2[4] ^= RC4[r]
    temp2[5] ^= RC3[r]
    # 5. 逆MixColumn（与加密相同，因自逆）
    Stt_new = temp2[:]  # 复制
    for j in range(4):
        Stt_new[j] ^= (Stt_new[j + 8] ^ Stt_new[j + 12])
        Stt_new[j + 4] ^= Stt_new[j + 12]
    return Stt_new


#模块二：函数data_genetate()，产生64bit随机密钥，数据格式为16个半字节数组
def data_genetate():    
    data = []       #将每一个随机数按16个半字节进行存储
    lists = [0x0, 0x1, 0x2, 0x3, 0x4, 0x5, 0x6, 0x7, 0x8, 0x9, 0xa, 0xb, 0xc, 0xd, 0xe, 0xf]    
    for i in range(16):
        item = random.choice(lists)
        data.append(item)
    return data
    
#模块三：函数data_list_to_csv()：将列表中元素（每一个明文数据）存储到本地csv表格中
def data_list_to_csv(data_list, filename):
    with open(filename, mode ='w',newline='') as file:
        writer = csv.writer(file)
        for item in data_list:
            writer.writerow(item)

#模块四：从本地csv表格中逐行读取数据
def read_csv_data(filename):
    data = []
    with open(filename, mode ='r', encoding = 'utf-8') as file:
        csv_reader = csv.reader(file)
        #逐行读取数据
        for row in csv_reader:
            #将指定列的数据转换为整型
            for col in range(len(row)):
                row[col] = int(row[col])
            data.append(row)
    return data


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

#第32轮密文（全轮加密后的结果）
#Stt = [0xa, 0x1, 0x7, 0xd, 0x6, 0xb, 0xd, 0x4, 0xb, 0xe, 0xe, 0xb, 0x9, 0x9, 0x6, 0xf]

#从本地csv表格中逐行读取明文数据,data_P为二维列表，即二维张量
data_P = read_csv_data("C_list_diff_1.csv")

#进行第一次实验，利用K_7_list.csv第一行100个候选秘钥，分别对
for i in range(100):
  C_d_list_diff = []       #用来存储解密1轮后的结果（即第6轮密文）
  C_s_list_diff = []       #用来存储解密1轮后再进行S盒逆运算的结果（即第6轮密文）
  #filename = f"C_list_diff_{i+1}.csv"
  #data_P = read_csv_data(filename)
  key = read_Key_csv("K_7_list.csv",0,i)    #从本地候选密钥K_7_list.csv表格中正确读取秘钥

  #print(data_P[0])
  #print(key)
  
  for k in range(10000):
    #将C_list解密1轮
    Stt = data_P[k][:]          # 浅拷贝,复制明文
    
    # 解密一轮（对应加密第6轮，r=6），不同轮数对应不同的轮密钥，主要体现在TK[i]
    r = 6
    Stt_6 = decrypt_one_round(Stt, r, key)  #解密1轮
    Stt_6_s = Sbox_inv(Stt_6)               #对解密1轮结果后再作逆S变换
    
    C_d_list_diff.append(Stt_6)
    C_s_list_diff.append(Stt_6_s)

  #将当前密钥的密文列表保存到文件
  data_list_to_csv(C_d_list_diff, f'C_d_list_diff_{i+1}.csv')
  data_list_to_csv(C_s_list_diff, f'C_s_list_diff_{i+1}.csv')
  # 可选：释放内存或输出提示
  print(f'第{i+1}个密钥解密1轮结果已保存。')
    
   
    






