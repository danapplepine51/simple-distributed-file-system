service FileService {

   string readQuorum(1:string filename),
   bool writeQuorum(1:string filename, 2:string content, 3:string version),

   i32 readVersion(1:string filename),

   string readCoord(1:string filename),
   bool writeCoord(1:string filename, 2:string content),

   string read(1:string filename, 2:string client_id),
   bool write(1:string filename, 2:string content, 3:string client_id),

   string requestCoord(1:string filename, 2:string content, 3:string op, 4:string client_id)
}