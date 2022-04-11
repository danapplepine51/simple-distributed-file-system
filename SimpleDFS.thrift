service FileService {

   string read(1:string filename),
   bool write(1:string filename, 2:string content),

   string readQuorum(1:string filename),
   bool writeQuorum(1:string filename, 2:string content),

   string readCoord(1:string filename),
   bool writeCoord(1:string filename, 2:string content),
   
}