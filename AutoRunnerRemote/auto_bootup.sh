#!/bin/bash

count=0
while read p; do
   if [ $count == 0  ]; then
      SERVER_COMMAND_0=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 1  ]; then
      SERVER_COMMAND_1=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 2  ]; then
      SERVER_COMMAND_2=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 3  ]; then
      SERVER_COMMAND_3=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 4  ]; then
      SERVER_COMMAND_4=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 5 ]; then
      SERVER_COMMAND_5=`echo $p | cut --complement -f 1 -d' '`
   elif [ $count == 6 ]; then
      SERVER_COMMAND_6=`echo $p | cut --complement -f 1 -d' '`
   fi 
   count=`echo "scale=0;$count + 1" | bc`
done < commands.txt

count=0
while read p; do
   varname=`echo $p | cut  -f 1 -d' '`
   varval=`echo $p | cut --complement -f 1 -d' '`
   setenvstring="$setenvstring setenv $varname $varval &&"
   if [ $varname == "PROJ_PATH" ] ; then
      PROJ_PATH=`echo $p | cut --complement -f 1 -d' '`
   fi
   count=`echo "scale=0;$count + 1" | bc`
done < env.txt

count=0
while read p; 
do
  address=`echo $p | awk '{print $2}'`
  if [ $count == 0 ] ; then
     SERVER_0_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 1 ] ; then
     SERVER_1_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 2 ] ; then
     SERVER_2_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 3 ] ; then
     SERVER_3_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 4 ] ; then
     SERVER_4_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 5 ] ; then
     SERVER_5_IP=`echo $p | cut --complement -f 1 -d' '`
  elif  [ $count == 6 ] ; then
     SERVER_6_IP=`echo $p | cut --complement -f 1 -d' '`
  fi
  count=`echo "scale=0;$count + 1" | bc`
done < machine.txt

echo $setenvstring

#Get the user ID

USERID=`whoami`

#Start the server 0
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_0 & "`
echo "ssh -t -n -f $USERID@$SERVER_0_IP  \"csh -c '$CA'\" > /dev/null"  > command0.sh
source command0.sh

#Start the server 1
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_1 & "`
echo "ssh -t -n -f $USERID@$SERVER_1_IP  \"csh -c '$CA'\" > /dev/null"  > command1.sh
source command1.sh

#Start the server 2
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_2 & "`
echo "ssh -t -n -f $USERID@$SERVER_2_IP  \"csh -c '$CA'\" > /dev/null"  > command2.sh
source command2.sh

#Start the server 3
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_3 & "`
echo "ssh -t -n -f $USERID@$SERVER_3_IP  \"csh -c '$CA'\" > /dev/null"  > command3.sh
source command3.sh

#Start the server 4
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_4 & "`
echo "ssh -t -n -f $USERID@$SERVER_4_IP  \"csh -c '$CA'\" > /dev/null"  > command4.sh
source command4.sh

#Start the server 5
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_5 & "`
echo "ssh -t -n -f $USERID@$SERVER_5_IP  \"csh -c '$CA'\" > /dev/null"  > command5.sh
source command5.sh

#Start the server 6
CA=`echo "$setenvstring cd $PROJ_PATH &&  nohup $SERVER_COMMAND_6 & "`
echo "ssh -t -n -f $USERID@$SERVER_6_IP  \"csh -c '$CA'\" > /dev/null"  > command6.sh
source command6.sh

# Sleep for a few seconds so the server can startup 
echo "Sleeping while waiting for the server to bootup"
sleep 2
echo "The server should have booted up by now"

##### Assign Points ####
# echo "ssh -t -n -f $USERID@$SERVER_IP  ' ps -ef  > log_0  ' "  > grade0.sh
# echo "ssh -t -n -f $USERID@$NODE_0_IP  ' ps -ef > log_1  ' "  > grade1.sh
# echo "ssh -t -n -f $USERID@$NODE_1_IP  ' ps -ef  > log_2  ' "  > grade2.sh
# echo "ssh -t -n -f $USERID@$NODE_2_IP  ' ps -ef  > log_3  ' "  > grade3.sh
# echo "ssh -t -n -f $USERID@$NODE_3_IP  ' ps -ef > log_4  ' "  > grade4.sh
# echo "ssh -t -n -f $USERID@$NODE_4_IP  ' ps -ef > log_5  ' "  > grade5.sh
########################
