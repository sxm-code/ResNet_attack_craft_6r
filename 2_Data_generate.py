#随机生成n组64bit明文数据，数据格式为16个半字节数组
import random
import csv

#函数data_genetate()：产生64bit随机明文数据，数据格式为16个半字节数组
def data_genetate():	
	data = []		#将每一个随机数按16个半字节进行存储
	lists = [0x0 , 0x1 , 0x2 , 0x3 , 0x4 , 0x5 , 0x6 , 0x7 , 0x8 , 0x9 , 0xa , 0xb , 0xc , 0xd , 0xe , 0xf]	
	for i in range(16):
		item = random.choice(lists)
		data.append(item)
	return data

#函数data_list_to_csv()：将列表中元素（每一个明文数据）存储到本地csv表格中
def data_list_to_csv(data_list, filename):
	with open(filename, 'w',newline='') as file:
		writer = csv.writer(file)
		for item in data_list:
			writer.writerow(item)


data_list = []		#用于存储随机明文数据，列表元素同样为列表形式
for i in range(0,5):
	data = data_genetate()
	print(data)
	data_list.append(data)

print(data_list)	
data_list_to_csv(data_list, 'data_list.csv')
