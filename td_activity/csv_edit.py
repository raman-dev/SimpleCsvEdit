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
parser.add_argument('-pre','--prefix',type=str)#match prefix
parser.add_argument('-out','--output',type=str) 
parser.add_argument('-repl','--replace',type=str)
#function flag no args
# parser.add_argument('-map',action='store_true')
# parser.add_argument('-prepend',action='store_true')
# parser.add_argument('-pop',action='store_true')
# parser.add_argument('-trunc',action='store_true')
parser.add_argument('-func',choices=['map','prepend','pop','trunc','simplify'],required=True)

#row col args
parser.add_argument('-ri','-ridx','--rowIndex',type=int)
parser.add_argument('-rv','-rvals','--rowValues',action='extend',nargs="*")
#no way to know really unless we know something about the data first
parser.add_argument('-cn','-cname','--colName',type=str)
parser.add_argument('-ci','-cidx','--colIndex',type=int)

@dataclass
class Operation:
    filename:str = None
    func:str = None
    
    regexIn:str = None

    rowIndex:int  = -1
    colIndex:int = -1
    colName: str = None

    rowValues: list = None
    prefix:str = None
    output:str = None
    replace:str = None

op = Operation()
parser.parse_args(namespace=op)

# print(f'args => {op}')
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


class OpHandler:
    def __init__(self, name):
        self.name = name
    def validate(**kwargs):
        pass
    def handle(*args,**kwargs):
        pass


class OpDelegator:
    """docstring for OpDelegator."""
    def __init__(self):
        self.handlerMap = {}

    def register(self,handler: OpHandler):
        if handler is None or not isinstance(handler,OpHandler):
            raise ValueError(f"Handler is of type {type(handler)}, Handler cannot be None and must be of type OpHandler")
        self.handlerMap[handler.name] = handler

    def delegate(self,op: Operation):
        if not op.func in self.handlerMap:
            raise LookupError(f"No handler for function: {op.func}")

        kwargs=vars(op)
        # print(kwargs)
        self.handlerMap[op.func].validate(**kwargs)
        self.handlerMap[op.func].handle(op)
    

class MapHandler(OpHandler):
    def validate(self,regexIn: str,replace: str,colIndex:int =-1,colName:str=None,**kwargs):
        #map needs a regin and a regout with a ci or cname not both
        #cname takes precedent over ci if both present
        if regexIn is None or not isValidRegex(regexIn):
            raise ValidationError(f"Invalid regexIn: {regexIn}")
            
        if replace is None or not isValidRegex(replace):
            raise ValidationError(f"Invalid replace: {replace}")
        
        #map 
        #valid filename
        #valid regixin
        #valid regixout
        #check valid ci or cname
        #cname takes priority if both present
        if colIndex == -1 and colName is None:
            raise ValueError("No colIndex or colName specified")

        return True
    
    def handle(self,op,**kwargs):
        #check col outside num cols
        #assume first row is header row
        # print(op.regexIn,op.replace)
        pattern = re.compile(op.regexIn)
        
        with open(op.filename,'r+') as file:
            firstLine = file.readline()
            vals = firstLine.split(",")
            colIndex = -1#
            if not op.colName is None:
                #check for colName
                #convert to a column index
                for i,v in enumerate(vals):
                    # print(v.lower(),op.colName.lower())
                    t = v 
                    #check quote encapsulated
                    if t[0] == t[-1] and t[0] == '"':
                        t = v[1:-1]
                    if t.lower() == op.colName.lower():
                        colIndex = i
                        break
            #no colName provided use colIndex provided
            if op.colIndex != -1 and colIndex == -1:
                colIndex = op.colIndex

            # print(f"colIndex: {colIndex}")
            outputRows =[firstLine]
            #colName >> colIndex  iff both provided
            line = file.readline()
            while line != "":
                row = line.split(",")
                #check row has enough columns for index
                if colIndex < len(row):
                    #match 
                    #remove the quotes
                    t = row[colIndex]
                    quoteWrap = t[0] == t[-1] and t[0] == '"'
                    
                    if quoteWrap:
                        t = t[1:-1]
                    if pattern.fullmatch(t):
                        row[colIndex] = op.replace
                        # print(row)
                        if quoteWrap:
                            row[colIndex] = '"' + op.replace+'"' 

                outputRows.append(",".join(row))
                # print(line)
                line = file.readline()
            #rewrite name of open file 
            file.truncate(0)
            file.seek(0)   
            # with open(f'{op.filename[0:-4]}_edit.csv',"w",encoding="utf-8") as outFile:
                # outFile.writelines(outputRows)
            file.writelines(outputRows)
        #if cname arg exists if cname not in header row raise error 
        #no col with name 

class PrependHandler(OpHandler):
    def validate(self,rowValues: list,**kwargs):
        #what does this do 
        #prepend a row to the entire file 
        if rowValues is None:
            raise ValueError("--rowVals cannot be None")
    def handle(self,op,**kwargs):
        with open(op.filename,'r+') as f:
            lines = [",".join(['"' + str(x) +'"' for x in op.rowValues]) + "\n"]
            lines += f.readlines()

            f.truncate(0)
            f.seek(0)

            f.writelines(lines)

class SimplifyHandler(OpHandler):
    def validate(self,prefix:str,replace: str,**kwargs):
        if not prefix is None and type(prefix) != str:
            raise ValueError("prefix cannot be None and must be of type str")

        if prefix and (replace is None or type(replace) != str):
            raise ValueError("Must specify output of type str with prefix arg")

        return True

    """
    take long space strings and shrink them to size 1 space strings
    """
    def simplify(self,row:str ):
        newrow = re.sub(re.compile(r'\s+'),' ',row)#convert multispace gaps to single space
        newrow = re.sub(re.compile(r'\s*\_[A-Z](\s*)'),"",newrow)#remove any random _(SINGLE char) strings
        newrow = re.sub(re.compile(r'(\s+)#[0-9]+(\s*)'),"",newrow)#remove any #(SOME integer) strings 
        # print(f'before: {row}' + f'after: {newrow}\n')
        return newrow

    def handle(self,op,**kwargs):    
        prefix = op.prefix
        replace = op.replace
        with open(op.filename,'r+') as f:
            newlines = []
            line = self.simplify(f.readline())
            while line != "":
                #split
                newline = ""
                #for comma separated value in this row
                for colValue in line.split(","):
                    newColValue = colValue
                    if colValue != "":
                        t = colValue
                        quoteWrap = t[0] == t[-1] and t[0] == '"'
                        #prefix is not none and not empty
                        if prefix and prefix != "":
                            if colValue.strip('"').startswith(prefix):
                                #what is a line a line is a csv line
                                #value0,value1,value2
                                #values are encapsulated by "value_x"
                                newColValue = replace
                                if quoteWrap:
                                    newColValue = '"' + newColValue + '"'
                    if newline != "":#not the first value
                        newline += ","
                    #simplify the string
                    newline += self.simplify(newColValue)
                newlines.append(newline + "\n")
                line = f.readline()
            f.truncate(0)
            f.seek(0)

            f.writelines(newlines)

delegator = OpDelegator()
delegator.register(MapHandler("map"))
delegator.register(PrependHandler("prepend"))
delegator.register(SimplifyHandler("simplify"))

delegator.delegate(op)

"""
    better solution?
    
    trie?

    food basics      _f

    tim hortons #43  _f
                #99  _f

    mcdonald s  #948 _f

    simplify 
    multispace to single space separations

    food basics _f
    tim hortons #43 _f
    mcdonald s #948 _f

    mid or suffix #xyz is non identifying information remove from all col values
    suffix likely #_c is non identifying information remove from all values
    

"""