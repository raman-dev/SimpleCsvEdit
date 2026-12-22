import re

from .handler import OpHandler
from .my_errors import ValidationError

def isValidRegex(regexStr: str):
    try:
        re.compile(regexStr)
        return True
    except re.error as e:
        print(e)
        return False

class MapHandler(OpHandler):
    def validate(
        self,
        regexIn: str,
        replace: str,
        colIndex: int = -1,
        colName: str = None,
        **kwargs,
    ):
        # map needs a regin and a regout with a ci or cname not both
        # cname takes precedent over ci if both present
        if regexIn is None or not isValidRegex(regexIn):
            raise ValidationError(f"Invalid regexIn: {regexIn}")

        if replace is None or not isValidRegex(replace):
            raise ValidationError(f"Invalid replace: {replace}")

        # map
        # valid filename
        # valid regixin
        # valid regixout
        # check valid ci or cname
        # cname takes priority if both present
        if colIndex == -1 and colName is None:
            raise ValueError("No colIndex or colName specified")

        return True

    def handle(self, op, **kwargs):
        # check col outside num cols
        # assume first row is header row
        # print(op.regexIn,op.replace)
        pattern = re.compile(op.regexIn)

        with open(op.filename, "r+") as file:
            firstLine = file.readline()
            vals = firstLine.split(",")
            colIndex = -1  #
            if not op.colName is None:
                # check for colName
                # convert to a column index
                for i, v in enumerate(vals):
                    # print(v.lower(),op.colName.lower())
                    t = v
                    # check quote encapsulated
                    if t[0] == t[-1] and t[0] == '"':
                        t = v[1:-1]
                    if t.lower() == op.colName.lower():
                        colIndex = i
                        break
            # no colName provided use colIndex provided
            if op.colIndex != -1 and colIndex == -1:
                colIndex = op.colIndex

            # print(f"colIndex: {colIndex}")
            outputRows = [firstLine]
            # colName >> colIndex  iff both provided
            line = file.readline()
            while line != "":
                row = line.split(",")
                # check row has enough columns for index
                if colIndex < len(row):
                    # match
                    # remove the quotes
                    t = row[colIndex]
                    quoteWrap = t[0] == t[-1] and t[0] == '"'

                    if quoteWrap:
                        t = t[1:-1]
                    if pattern.fullmatch(t):
                        row[colIndex] = op.replace
                        # print(row)
                        if quoteWrap:
                            row[colIndex] = '"' + op.replace + '"'

                outputRows.append(",".join(row))
                # print(line)
                line = file.readline()
            # rewrite name of open file
            file.truncate(0)
            file.seek(0)
            # with open(f'{op.filename[0:-4]}_edit.csv',"w",encoding="utf-8") as outFile:
            # outFile.writelines(outputRows)
            file.writelines(outputRows)
        # if cname arg exists if cname not in header row raise error
        # no col with name
