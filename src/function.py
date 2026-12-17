from tokentype import TokenType
from sab_token import Token



class Function:
    def __init__(self, token: Token, return_type: TokenType, identifier: str, params: list, body: list, closure: list):
        self.token = token
        self.type = return_type
        self.identifier = identifier
        self.params = params
        self.body = body
        self.closure = closure

    def __str__(self):
        return f"<func {self.identifier}>"



def sab_char(val):
    return chr(val) if isinstance(val, int) else str(val)[0]



class SABError(Exception): pass



def sab_error(msg="Error raised"):
    raise SABError(msg)



def sab_isinstance(val, expected):
    if expected is None:
        return val is None
    if expected is int:
        return isinstance(val, int) and not isinstance(val, bool)
    if expected is sab_char:
        return isinstance(val, str) and len(val) == 1
    return isinstance(val, expected)



BUILTINS = {
    'int': int,
    'float': float,
    'str': str,
    'char': sab_char,
    'bool': bool,
    'isinstance': sab_isinstance,
    'error': sab_error
}