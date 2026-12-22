import re
from .handler import OpHandler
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
