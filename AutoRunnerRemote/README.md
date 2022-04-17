# File Structure
commands.txt
* server_command python3 FileServer.py (Server id) (Config File Path)
e.g.
    server_command python3 FileServer.py 0 Config_Files/dfs_config_remote.json

# Step
0. If you have Thift lib, please copy on the "lib" directory(In the same directory of Node.py and SuperNode.py).
1. Specify the directory that has Node.py and SuperNode.py contains inside commands.txt
2. (IMPORTANT) Server IP address must match with the config file desired to be used!!!!!
    (i.e if server id=0 ip=csel-kh4240-04.cselabs.umn.edu in config file, server_0 in machine.txt has to be csel-kh4240-04.cselabs.umn.edu)
3. Run grading.sh
4. Run python3 Client.py (client_id) (config file) to run your client
