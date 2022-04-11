from pickle import NONE
from re import L
import sys
import glob
import time
import hashlib
from typing import DefaultDict
from webbrowser import Chrome

# sys.path.append('gen-py')
# sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])

from thrift.transport import TSocket
from thrift.transport import TTransport
from thrift.protocol import TBinaryProtocol

from SimpleDFS import FileService

def main():
                
    transport = TSocket.TSocket('localhost', 9500)
    transport = TTransport.TBufferedTransport(transport)
    protocol = TBinaryProtocol.TBinaryProtocol(transport)
    client = FileService.Client(protocol)

    transport.open()
    transport.close()
    

if __name__ == '__main__':
    main()