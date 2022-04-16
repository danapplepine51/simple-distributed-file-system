service FileService {

   i32 readVersion(1:string filename),
   list<string> readFilesList(),

   string readQuorum(1:string filename),
   string writeQuorum(1:string filename, 2:string content, 3:i32 version),

   string readCoord(1:string filename),
   string writeCoord(1:string filename, 2:string content),

   string requestCoord(1:string filename, 2:string content, 3:string op, 4:string client_id),

   list<list<string>> checkFiles(),
   string read(1:string filename, 2:string client_id),
   string write(1:string filename, 2:string content, 3:string client_id),

}