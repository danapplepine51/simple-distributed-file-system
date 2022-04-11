from thrift.transport import TSocket
from thrift.transport import TTransport
from thrift.protocol import TBinaryProtocol
from thrift.server import TServer

import glob
import sys

sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])
sys.path.insert(1, glob.glob('/project/song0254/csci5105/lib/opencv/build/lib/python3')[0])

from SimpleDFS import FileService

class Node:
    def __init__(self, ip='localhost', port=9500, id=-1, is_coord=False) -> None:
        self.ip = ip
        self.port = port
        self.id = id
        self.coordinator = is_coord

    def read(self) -> str:
        pass

    def write(self) -> bool:
        pass

    def readQuorum(self) -> str:
        pass
    
    def writeQuorum(self) -> bool:
        pass

def main():
    handler = Node()
    processor = FileService.Processor(handler)
    transport = TSocket.TServerSocket(host=None, port=9500)
    tfactory = TTransport.TBufferedTransportFactory()
    pfactory = TBinaryProtocol.TBinaryProtocolFactory()

    # server = TServer.TSimpleServer(processor, transport, tfactory, pfactory)

    # You could do one of these for a multithreaded server
    server = TServer.TThreadedServer(
        processor, transport, tfactory, pfactory)
    # server = TServer.TThreadPoolServer(
    #     processor, transport, tfactory, pfactory)
    try:
        print('Starting the server...')
        server.serve()
    except:
        print('Exception')

    print('done.')

if __name__ == '__main__':
    main()
