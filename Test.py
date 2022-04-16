from threading import Thread
from typing import DefaultDict
import sys
import glob
import time

from Client import Client
import FileServer

sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])

def test_heavy_load():
    def heavy_load(client, filename, content):
        client.write(filename, content)
        client.write(filename, content)
        client.read(filename)
        client.write(filename, content)
        client.read(filename)
        client.write(filename, content)
        client.write(filename, content)
        client.write(filename, content)
        client.read(filename)
        client.read(filename)
        client.read(filename)
        client.read(filename)
    
    test_filename = "test_file"

    client0 = Client("0", "Config_Files/dfs_config.json")
    client1 = Client("1", "Config_Files/dfs_config.json")
    client2 = Client("2", "Config_Files/dfs_config.json")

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


def test_reading_heavy():
    def reading_heavy(client, filename):
        for i in range(10):
            client.read(filename)

    test_filename = "test_file"

    client0 = Client("0", 'Config_Files/dfs_config.json')
    client1 = Client("1", 'Config_Files/dfs_config.json')
    client2 = Client("2", 'Config_Files/dfs_config.json')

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


def test_writing_heavy():
    def writing_heavy(client, filename, content):
        for i in range(10):
            client.write(filename, content)

    test_filename = "test_file"

    client0 = Client("0", 'Config_Files/dfs_config.json')
    client1 = Client("1", 'Config_Files/dfs_config.json')
    client2 = Client("2", 'Config_Files/dfs_config.json')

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

def test_correctness():
    def writing(client, filename, content):
        print(client.write(filename, content))
    
    def reading(client, filename):
        print(client.read(filename))

    test_filename = "test_file"

    client0 = Client("0", 'Config_Files/dfs_config.json')
    client1 = Client("1", 'Config_Files/dfs_config.json')
    client2 = Client("2", 'Config_Files/dfs_config.json')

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

if __name__ == '__main__':
    config = "Config_Files/dfs_config.json"
    if len(sys.argv) == 2:
        config = sys.argv[1]
        
    th_lst = []
    for i in range(7):
        th = Thread(target=FileServer.main, args=(str(i), config))
        th.start()
        th_lst.append(th)

    time.sleep(3)
    test_heavy_load()

    for th in th_lst:
        th.join()
