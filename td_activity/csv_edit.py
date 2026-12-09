import csv 
import sys 
import argparse
from pathlib import Path
from dataclasses import dataclass
import re

#rename vendor names  for accountactivity csv from TD BANK
"""
    example:
        tim hortons #23 -> tim hortons
        mcdonald's #54 -> mcdonald's 

        also support renaming vendor names to something else

        vendor_x -> vendor_y

        create suffix prefix maps?
        
        
        csv_edit -f fname -rin -ridx 0 -r "colValues"
        csv_edit -f fname -prepend -r "colValues"
        csv_edit -f fname -trunc 
        csv_edit -f fname -map -cname vendor --regIn "TIM HORTONS*" "TIM HORTONS"
        csv_edit -f fname -map -cname vendor --regIn "MCDONALD'S*" "MCDONALD'S"
        csv_edit -f fname -map -cname vendor -rin "ENDZIN*" "BET365"
        csv_edit -f fname -map -cname vendor -rin "BET365"



"""
# print(f'Num args {len(sys.argv)}')
# print(f'Script name: {sys.argv[0]}')
# print(f'Arguments: {sys.argv[1:]}')

parser = argparse.ArgumentParser(
    prog="SimpleCsvEdit",
    description="Simple edits on a csv row insertion or value edit based on regex condition")

parser.add_argument('-f','--filename',required=True,type=str)
parser.add_argument('-rin','-regIn','--regexIn',type=str)
parser.add_argument('-rout','-regOut','--regexOut',type=str)

#function flag no args
# parser.add_argument('-map',action='store_true')
# parser.add_argument('-prepend',action='store_true')
# parser.add_argument('-pop',action='store_true')
# parser.add_argument('-trunc',action='store_true')
parser.add_argument('-func',choices=['map','prepend','pop','trunc'],required=True)

#row col args
parser.add_argument('-ri','-ridx','--rowIndex',type=int)
parser.add_argument('-rv','-rvals','--rowValues',type=list)
#no way to know really unless we know something about the data first
parser.add_argument('-cn','-cname','--colName',type=str)
parser.add_argument('-ci','-cidx','--colIndex',type=int)

@dataclass
class Operation:
    filename:str = None
    func:str = None
    
    regexIn:str = None
    regexOut:str = None

    rowIndex:int  = -1
    colIndex:int = -1

op = Operation()
parser.parse_args(namespace=op)

print(f'args => {op}')
p = Path(op.filename)

if not p.is_file():
    print ("Not a valid filepath")


def isValidRegex(regexStr: str):
    try:
        re.compile(regexStr)
        return True
    except re.error as e:
        print(e)
        return False

class ValidationError(ValueError):
    pass
#perform the operation
#validate all required params available for particular op
match op.func:
    case "map":
        #map needs a regin and a regout with a ci or cname not both
        #cname takes precedent over ci if both present
        if op.regexIn is None or not isValidRegex(op.regexIn):
            raise ValidationError(f"Invalid regexIn: {op.regexIn}")
            
        if op.regexOut is None or not isValidRegex(op.regexOut):
            raise ValidationError(f"Invalid regexOut: {op.regexOut}")

        #map 
        #valid filename
        #valid regixin
        #valid regixout
        #check valid ci or cname
        #cname takes priority if both present
        if op.colIndex == -1 and op.colName is None:
            raise ValueError("No colIndex or colName specified")

        with open(op.filename,"r+"):
        #check col outside num cols
        #assume first row is header row
            if op.colName:
                pass

        #if cname arg exists if cname not in header row raise error 
        #no col with name 
    case "pop":
        pass
    case "prepend":
        pass

