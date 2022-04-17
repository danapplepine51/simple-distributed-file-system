from threading import Thread
from typing import DefaultDict
import sys
import glob
import time

from Client import Client
import FileServer
import json

# sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])
sys.path.insert(0, glob.glob('./lib/*')[0])

def readConfig(filename):
    config = {}
    with open(filename, 'r') as json_file:
        json_data = json.load(json_file)
        config["read_quorum"] = json_data["read_quorum"]
        config["write_quorum"] = json_data["write_quorum"]
        config["num_server"] = json_data["num_server"]

        server_list = []
        for id, server_id in enumerate(json_data['server']):
            if id >= config["num_server"]:
                break
            server_list.append(json_data['server'][server_id])

        config["list_server"] = server_list

    return config



def test_heavy_load(config='Config_Files/dfs_config.json'):
    def heavy_load(client, filename, content):
        print(client.write(filename, content))
        print(client.write(filename, content))
        print(client.read(filename))
        print(client.write(filename, content))
        print(client.read(filename))
        print(client.write(filename, content))
        print(client.write(filename, content))
        print(client.write(filename, content))
        print(client.read(filename))
        print(client.read(filename))
        print(client.read(filename))
        print(client.read(filename))

    test_filename = "test_file"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=heavy_load, args=(client0, test_filename, "test1"))
    th2 = Thread(target=heavy_load, args=(client1, test_filename, "test2"))
    th3 = Thread(target=heavy_load, args=(client2, test_filename, "test3"))
    th_lst = [th1, th2, th3]

    start = time.time()
    for th in th_lst:
        th.start()

    for th in th_lst:
        th.join()
    end = time.time()
    print("Test Heavy Load. Elapsed: {}".format(end - start))


def test_reading_heavy(config='Config_Files/dfs_config.json'):
    def reading_heavy(client, filename):
        for i in range(10):
            print(client.read(filename))

    test_filename = "file1"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=reading_heavy, args=(client0, test_filename))
    th2 = Thread(target=reading_heavy, args=(client1, test_filename))
    th3 = Thread(target=reading_heavy, args=(client2, test_filename))
    th_lst = [th1, th2, th3]

    start = time.time()
    for th in th_lst:
        th.start()

    for th in th_lst:
        th.join()
    end = time.time()
    print("Test Reading Heavy. Elapsed: {}".format(end - start))


def test_writing_heavy(config='Config_Files/dfs_config.json'):
    def writing_heavy(client, filename, content):
        for i in range(10):
            print(client.write(filename, content))

    test_filename = "file1"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=writing_heavy, args=(client0, test_filename, "test1"))
    th2 = Thread(target=writing_heavy, args=(client1, test_filename, "test2"))
    th3 = Thread(target=writing_heavy, args=(client2, test_filename, "test3"))
    th_lst = [th1, th2, th3]

    start = time.time()
    for th in th_lst:
        th.start()

    for th in th_lst:
        th.join()
    end = time.time()
    print("Test Writing Heavy. Elapsed: {}".format(end - start))

def bootServer(config_file):
    config = readConfig(config_file)
    for i in range(config['num_server']):
        th = Thread(target=FileServer.main, args=(str(i), config_file))
        th.start()
    print("Boot up server")
    time.sleep(3)

def test_correctness(config='Config_Files/dfs_config.json'):
    def writing(client, filename, content):
        print(client.write(filename, content))
    
    def reading(client, filename):
        print(client.read(filename))

    test_filename = "file1"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=writing, args=(client0, test_filename, "test0"))
    th2 = Thread(target=writing, args=(client1, test_filename, "test1"))
    th3 = Thread(target=reading, args=(client2, test_filename))

    th1.start()
    time.sleep(0.01)
    th2.start()
    time.sleep(0.01)
    th3.start()

    th1.join()
    th2.join()
    th3.join()

def test_case4(config='Config_Files/dfs_config.json'):
    def writing(client, filename, content):
        for i in range(5):
            print(client.write(filename, content))
    
    def reading(client, filename):
        print(client.read(filename))

    test_filename = "file1"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=writing, args=(client0, test_filename, "test0"))
    th2 = Thread(target=writing, args=(client1, test_filename, "test1"))
    th3 = Thread(target=reading, args=(client2, "test_file"))

    th1.start()
    th2.start()
    th3.start()

    th1.join()
    th2.join()
    th3.join()

def test_case5(config='Config_Files/dfs_config.json'):
    def writing(client, filename, content):
        for i in range(5):
            print(client.write(filename, content))
    
    def reading(client, filename):
        print(client.read(filename))

    test_filename = "file1"

    client0 = Client("0", config)
    client1 = Client("1", config)
    client2 = Client("2", config)

    th1 = Thread(target=writing, args=(client0, test_filename, "test0"))
    th2 = Thread(target=writing, args=(client1, test_filename, "test1"))
    th3 = Thread(target=reading, args=(client2, "not_exited!!!!"))

    th1.start()
    th2.start()
    th3.start()

    th1.join()
    th2.join()
    th3.join()

if __name__ == '__main__':
    # config = "Config_Files/dfs_config.json"
    # if len(sys.argv) == 2:
    #     config = sys.argv[1]

    option = input("Testing Server in 1.local 2.remote: ")
    if '1' in option:
        config = input("Type your config file: ")
        bootServer(config)
    elif '2' in option:
        print("Assume you booted up your own servers")
        config = input("Type your config file used for remote: ")
    
    option_str = "Choose your option: 1.correctness 2.read_heavy 3.write_heavy 4.test_case4 5.test_case5 6.stress: "
    option = input(option_str)
    if option == "1":    
        test_correctness(config)
    elif option == "2":
        test_reading_heavy(config)
    elif option == "3":
        test_writing_heavy(config)
    elif option == "4":
        test_case4(config)
    elif option == "5":
        test_case5(config)
    elif option == "6":
        test_heavy_load(config)
    else:
        print('Invalid Option: ^C to terminate')
    
    print("Test Done:  ^C to terminate and reload your server with different config file")
    
