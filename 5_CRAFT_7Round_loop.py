import random
import csv
import ast

#模块一：CRAFT算法加密函数
S = [0xc, 0xa, 0xd, 0x3, 0xe, 0xb, 0xf, 0x7, 0x8, 0x9, 0x1, 0x5, 0x0, 0x2, 0x4, 0x6]
P = [0xf, 0xc, 0xd, 0xe, 0xa, 0x9, 0x8, 0xb, 0x6, 0x5, 0x4, 0x7, 0x1, 0x2, 0x3, 0x0]
Q = [0xc, 0xa, 0xf, 0x5, 0xe, 0x8, 0x9, 0x2, 0xb, 0x3, 0x7, 0x4, 0x6, 0x0, 0x1, 0xd]

RC3= [0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4,
      0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5, 0x6, 0x7, 0x3, 0x1, 0x4, 0x2, 0x5]

RC4 = [0x1, 0x8, 0x4, 0x2, 0x9, 0xc, 0x6, 0xb, 0x5, 0xa, 0xd, 0xe, 0xf, 0x7, 0x3, 0x1,
       0x8, 0x4, 0x2, 0x9, 0xc, 0x6, 0xb, 0x5, 0xa, 0xd, 0xe, 0xf, 0x7, 0x3, 0x1, 0x8]

#加解密标志
dec = False ; # encryption : False , decryption : True

Tweak = [0x5, 0x4, 0xc, 0xd, 0x9, 0x4, 0xf, 0xf, 0xd, 0x0, 0x6, 0x7, 0x0, 0xa, 0x5, 0x8]

'''
#密钥为128bit,2组16个半字节数组
Key = [[0x2, 0x7, 0xa, 0x6, 0x7, 0x8, 0x1, 0xa, 0x4, 0x3, 0xf, 0x3, 0x6, 0x4, 0xb, 0xc] ,
       [0x9, 0x1, 0x6, 0x7, 0x0, 0x8, 0xd, 0x5, 0xf, 0xb, 0xb, 0x5, 0xa, 0xe, 0xf, 0xe]]

#Stt为明文
Stt = [0x5, 0x7, 0x3, 0x4, 0xf, 0x0, 0x0, 0x6, 0xd, 0x8, 0xd, 0x8, 0x8, 0xa, 0x3, 0xe]
'''

TK = [[0]*16 for _ in range(4)]

def Initialize_key():
    for i in range(16):
        TK[0][i] = Key[0][i] ^ Tweak[i]
        TK[1][i] = Key[1][i] ^ Tweak[i]
        TK[2][i] = Key[0][i] ^ Tweak[Q[i]]
        TK[3][i] = Key[1][i] ^ Tweak[Q[i]]

    if(dec):
        for j in range(4):
            for i in range(4):
                TK[j][i] ^= (TK[j][i + 8 ] ^ TK[j][i + 12])
                TK[j][i+4] ^= TK[j][i+12];
#MixColumn
def Round(r):
    for i in range(4):
        Stt[i] ^= (Stt[i + 8 ] ^ Stt[i + 12])
        Stt[i + 4] ^= Stt[i + 12]
  
    ind = r
    if(dec):
        ind = 31- r

    #AddConstant
    Stt[4] ^= RC4[ind]
    Stt[5] ^= RC3[ind]

    #AddTweakey
    for i in range(16):
        Stt[i] ^= TK[ind % 4][i]

    if(r != 31):
        Temp = [0] * 16

        #Permutation
        for i in range(16):
            Temp[P[i]] = Stt[i]
            #Stt_S[i] = Stt[P[i]] #中间获取S盒变换前数据

        #SBox
        for i in range(16):
            Stt[i] = S[Temp[i]]

    #Stt_hex =[hex(x)[2:] for x in Stt]
    ##print(f"第{r+1}轮: {Stt_hex}")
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


#模块五：从本地主密钥K.csv表格中正确读取秘钥

def read_Key_csv(filename):
    """
    从 CSV 文件中读取数据，每行两列，每列为列表的字符串表示，
    返回列表的列表，每个元素为 [第一列列表, 第二列列表]
    """
    data = []
    with open(filename, mode='r', encoding='utf-8') as file:
        csv_reader = csv.reader(file)
        for row in csv_reader:
            if not row:  # 跳过空行
                continue
            # 使用 ast.literal_eval 将字符串转换为列表
            col1 = ast.literal_eval(row[0].strip())
            col2 = ast.literal_eval(row[1].strip())
            # 确保列表元素是整数（它们已经是，但可以验证）
            data.append([col1, col2])
    return data
 


#CRAFT算法9轮迭代加密
#C_list = []           #用于存储正标签密文数据，列表元素同样为列表形式
#C_list_diff = []      #用于存储正标签固定输入差分异或密文数据，列表元素同样为列表形式


#从本地csv表格中逐行读取明文数据,data_P为二维列表，即二维张量
data_P = read_csv_data("P_list.csv")
data_P_diff = read_csv_data("P_list_diff.csv")  
#主密钥从本地K.csv中读取
K =  read_Key_csv("K.csv") 

'''
测试打印主密钥读取是否正确
# 例如第一行数据
Key = K[0]  # Key = [第一列列表, 第二列列表]
print("第一列:", Key[0])
print("第二列:", Key[1])

for i in range(len(K)):
    print(K[i])
'''

for key_idx, Key in enumerate(K, start=1):
     #Key = K[0]  
    #初始化加密密钥
    Initialize_key()
    C_list = []
    C_list_diff = [] 
    for i in range(0,10000):              
        print(f'第{key_idx}个密钥，第{i+1}组加密过程')
        
        # 加密 data_P[i]（使用副本避免修改原数据）
        Stt = data_P[i][:]          # 浅拷贝,复制明文
        #7轮迭代加密处理，密文结果为Stt
        for r in range(7):
            Round(r)    
        C_list.append(Stt)
        
        #再加密data_P_diff（使用副本避免修改原数据）
        Stt = data_P_diff[i][:]         # 浅拷贝,复制明文  
        #7轮迭代加密处理，密文结果为Stt
        for r in range(7):
            Round(r)    
        C_list_diff.append(Stt)

    # 将当前密钥的密文列表保存到文件
    data_list_to_csv(C_list, f'C_list_{key_idx}.csv')
    data_list_to_csv(C_list_diff, f'C_list_diff_{key_idx}.csv')

    # 可选：释放内存或输出提示
    print(f'第{key_idx}个密钥的密文已保存。')