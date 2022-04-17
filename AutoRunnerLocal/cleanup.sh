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


USERID=`whoami`

echo "ssh -t -n -f $USERID@$SERVER_0_IP  'pkill -f \".*$SERVER_COMMAND_0.*\"' -U $USERID" > kill_command_0.sh
echo "ssh -t -n -f $USERID@$SERVER_1_IP  'pkill -f \".*$SERVER_COMMAND_1.*\"' -U $USERID" > kill_command_1.sh
echo "ssh -t -n -f $USERID@$SERVER_2_IP  'pkill -f \".*$SERVER_COMMAND_2.*\"' -U $USERID" > kill_command_2.sh
echo "ssh -t -n -f $USERID@$SERVER_3_IP  'pkill -f \".*$SERVER_COMMAND_3.*\"' -U $USERID" > kill_command_3.sh
echo "ssh -t -n -f $USERID@$SERVER_4_IP  'pkill -f \".*$SERVER_COMMAND_4.*\"' -U $USERID" > kill_command_4.sh
echo "ssh -t -n -f $USERID@$SERVER_5_IP  'pkill -f \".*$SERVER_COMMAND_5.*\"' -U $USERID" > kill_command_5.sh
echo "ssh -t -n -f $USERID@$SERVER_6_IP  'pkill -f \".*$SERVER_COMMAND_6.*\"' -U $USERID" > kill_command_6.sh


source kill_command_0.sh
source kill_command_1.sh
source kill_command_2.sh
source kill_command_3.sh
source kill_command_4.sh
source kill_command_5.sh
source kill_command_6.sh
