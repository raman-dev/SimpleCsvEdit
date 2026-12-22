from .handler import OpHandler

class PrependHandler(OpHandler):
    def validate(self,rowValues: list,**kwargs):
        #what does this do 
        #prepend a row to the entire file 
        if rowValues is None:
            raise ValueError("--rowValues cannot be None")
    def handle(self,op,**kwargs):
        with open(op.filename,'r+') as f:
            lines = [",".join(['"' + str(x) +'"' for x in op.rowValues]) + "\n"]
            lines += f.readlines()

            f.truncate(0)
            f.seek(0)

            f.writelines(lines)
