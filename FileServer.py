import glob
import sys
import json

sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])

from thrift.transport import TSocket
from thrift.transport import TTransport
from thrift.protocol import TBinaryProtocol
from thrift.server import TServer

from SimpleDFS import FileService

def readConfig(filename, id):
    config = {}
    with open(filename, 'r') as json_file:
        json_data = json.load(json_file)
        server_data = json_data['server']
        config["id"] = id
        config["ip"] = server_data[id]["ip"]
        config["port"] = server_data[id]["port"]
        config["read_quorum"] = json_data["read_quorum"]
        config["write_quorum"] = json_data["write_quorum"]
        config["num_server"] = json_data["num_server"]

        server_list = []
        for server_id in json_data['server']:
            server_list.append(json_data['server'][server_id])

        config["list_server"] = server_list

    return config


class Server:
    def __init__(self, config_filename, id) -> None:
        self.config = readConfig(config_filename, id)
        self.ip = self.config["ip"]
        self.port = self.config["port"]
        self.id = self.config["id"]
        self.ip_coord = self.config['list_server'][0]['ip']
        self.port_coord = self.config['list_server'][0]['port']
        self.is_coord = self.id == '0'
        self.list_server = []

        if self.is_coord:
            self.list_server = self.config['list_server']

    #####################################
    ###### Client Request Function ######
    #####################################
    def read(self, filename) -> str:
        if self.is_coord:
            content = self.readCoord(filename)
            return content
        else:
            transport = TSocket.TSocket(self.ip_coord, self.port_coord)
            transport = TTransport.TBufferedTransport(transport)
            protocol = TBinaryProtocol.TBinaryProtocol(transport)
            client = FileService.Client(protocol)

            transport.open()
            content = client.readCoord(filename)
            transport.close()

            return content
    

    def write(self, filename, content) -> bool:
        if self.is_coord:
            succ = self.writeCoord(filename, content)
            return succ
        else:
            transport = TSocket.TSocket(self.ip_coord, self.port_coord)
            transport = TTransport.TBufferedTransport(transport)
            protocol = TBinaryProtocol.TBinaryProtocol(transport)
            client = FileService.Client(protocol)

            transport.open()
            succ = client.writeCoord(filename, content)
            transport.close()

            return succ

    #####################################
    ########## Quorum Function ##########
    #####################################
    def readQuorum(self, filename) -> str:
        pass
    
    def writeQuorum(self, filename, content) -> bool:
        pass

    ####################################
    ####### Coordinator Function #######
    ####################################
    def readCoord(self) -> str:
        pass
    
    def writeCoord(self) -> bool:
        pass


def main():
    handler = Server('dfs_config.json', "0")
    processor = FileService.Processor(handler)
    transport = TSocket.TServerSocket(host=None, port=handler.port)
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
