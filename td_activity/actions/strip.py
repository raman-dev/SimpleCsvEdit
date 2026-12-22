from .handler import OpHandler

class StripHandler(OpHandler):
    """docstring for StripHandler."""
    def validate(self,char,**kwargs):
        # return super().validate()
        if char is None or len(char) > 1:
            raise ValueError("Strip can only strip single characters")
        # print(f'strip this: {char}')
        return True
    
    def handle(self,op, **kwargs):
        with open(op.filename,'r+') as file:
            #do what for every value strip the strip char
            line = file.readline()
            # print(line,type(line))
            newlines = []
            while line != "":
                newline = "" 
                #exclude the newline character
                for val in line.split(","):
                    if newline != "":
                        newline += "," 
                    # print(val,val.strip(op.char))
                    newline += val.strip().strip(op.char)
                # print(newline)
                newlines.append(newline)
                line = file.readline()

            file.truncate(0)
            file.seek(0)
            file.writelines([line+"\n" for line in newlines])


    