import random
import csv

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
            Stt_S[i] = Stt[P[i]] #中间获取S盒变换前数据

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


'''
分阶段编写功能程序
'''

#随机生成100个主密钥Key,根据轮密钥编排规则，计算出第7轮对应轮密钥K_7r，同步将Key和K_7r保存在本地
K = []              #用于存储100个主密钥key
K_7 = []            #用于存储100个第7轮对应轮密钥K_7r
K_7_list = []       #用于存储100个第7轮对应轮密钥K_7r
for i in range(0,100):         
    #随机生成每次加密的密钥,密钥长度为128bit,所以用两次data_genetate()   
    Key = []        
    Key.append(data_genetate()) 
    Key.append(data_genetate()) 
    K.append(Key)
    #初始化加密密钥
    Initialize_key()
    K_7r = TK[2].copy()     # 注意复制，避免后续被修改
    K_7.append(K_7r)

'''
#打印测试主密钥key列表和轮密钥K_7r列表准确性
print(len(K))
for i in range(len(K)):
    print(K[i])
print("=" * 60)

print(len(K_7))
for i in range(len(K_7)):
    print(K_7[i])
'''

data_list_to_csv(K,'K.csv')
data_list_to_csv(K_7,'K_7.csv')

# 构建100组候选密钥，每组包含真实密钥 + 99个随机密钥
for real_key in K_7:
    # 生成99个随机密钥
    random_keys = [data_genetate() for _ in range(99)]
    # 组成一组：真实密钥 + 99个随机密钥
    k = [real_key] + random_keys
    K_7_list.append(k)

print(K_7_list)
data_list_to_csv(K_7_list,'K_7_list.csv')


