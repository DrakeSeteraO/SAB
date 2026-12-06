from tokentype import *
from sab_token import Token
from expression_parser import Expression_Parser
from expression_interpreter import Expression_Interpreter
from variable import Variable, Variable_Stack



class Break(Exception): pass



class Interpreter:
    def __init__(self, tokens: list[Token], interpret_mode=False, variables: Variable_Stack = None):
        self.tokens = [t for t in tokens if t.type != TokenType.COMMENT]
        self.cur = 0
        self.instructions = []
        self.interpret_mode = interpret_mode
        self.variables = variables if variables is not None else Variable_Stack()
        self.loops = 0
    


    def parse(self):
        while not self.at_end():
            if self.match({TokenType.SEMICOLON}):
                continue
            try:
                self.declaration()
            except SyntaxError as e:
                print(f"Syntax Error: {e}")
                self.panic_mode()
            except ValueError as e:
                print(f"Runtime Error: {e}")



    def panic_mode(self):
        self.advance()
        while not self.at_end():
            if self.previous().type == TokenType.SEMICOLON:
                return
            if self.tokens[self.cur].type in STATEMENT_TOKEN or self.tokens[self.cur].type == TokenType.RIGHT_BRACE:
                return
            self.advance()
  
  
    def declaration(self):
        if self.match({TokenType.VAR,
            TokenType.INT,
            TokenType.CHAR,
            TokenType.STR,
            TokenType.FLOAT,
            TokenType.HEX,
            TokenType.BIN}):
            self.variable_declaration()
        else:
            self.statement()
        
        
        
    def statement(self):
        if self.match({TokenType.PRINT}):
            self.print_statement()
        elif self.match({TokenType.LEFT_BRACE}):
            self.block()
        elif self.match({TokenType.IF}):
            self.if_statement()
        elif self.match({TokenType.WHILE}):
            self.while_statement()
        elif self.match({TokenType.FOR}):
            self.for_statement()
        elif self.match({TokenType.BREAK}):
            self.break_statement()
        else:
            self.expression_statement()
    
    
    
    def print_statement(self):
        result = self.expression_statement()
        
        if self.interpret_mode:
            if result is None:
                print('NULL')
            elif isinstance(result, bool):
                print('TRUE' if result else 'FALSE')
            else:
                print(result)
            
    
    
    def variable_declaration(self):
        var_type = self.previous()
        identifier = self.current()
        if identifier.type != TokenType.IDENTIFIER:
            raise SyntaxError(f"Expected variable name at line {identifier.line}, column {identifier.column}")
        self.advance()
        result = None
        if self.match({TokenType.EQUAL}):
            result = self.expression_statement()
        else:
            if not self.match({TokenType.SEMICOLON}) and not self.at_end():
                cur_token = self.current()
                raise SyntaxError(f"Expected ';' at line {cur_token.line}, column {cur_token.column}")
        self.variables.declare(var_type, identifier)
        self.variables.set_value(identifier, result)
    
    
    
    def expression(self):
        parser = Expression_Parser(self.tokens[self.cur:])
        tree, cur = parser.parse(check_end=False)
        self.cur += cur
        _, result = Expression_Interpreter(self.variables).get_expression(tree)
        if isinstance(result, Variable):
            result = result.value
        return result
    
    
    
    def expression_statement(self):
        result = self.expression()
        if not self.match({TokenType.SEMICOLON}) and not self.at_end():
            cur_token = self.current()
            raise SyntaxError(f"Unexpected trailing token '{cur_token.lexeme}' at line {cur_token.line}, column {cur_token.column}")
        return result
    
    
    
    def block(self):
        self.variables.enter_block()
        try:
            while not self.check(TokenType.RIGHT_BRACE) and not self.at_end():
                if self.match({TokenType.SEMICOLON}):
                    continue
                try:
                    self.declaration()
                except SyntaxError as e:
                    print(f"Syntax Error: {e}")
                    self.panic_mode()
                except ValueError as e:
                    print(f"Runtime Error: {e}")
            
            if not self.match({TokenType.RIGHT_BRACE}):
                cur_token = self.current()
                raise SyntaxError(f"Expected '}}' at line {cur_token.line}, column {cur_token.column}")
        finally:
            self.variables.exit_block()
            
    
    
    def if_statement(self):
        if not self.match({TokenType.LEFT_PAREN}):
            cur_token = self.current()
            raise SyntaxError(f"Expected '(' after 'if' at line {cur_token.line}, column {cur_token.column}")
        condition = self.expression()
        if not self.match({TokenType.RIGHT_PAREN}):
            cur_token = self.current()
            raise SyntaxError(f"Expected ')' after condition at line {cur_token.line}, column {cur_token.column}")

        if condition:
            self.statement()
            if self.match({TokenType.ELSE}):
                self.skip_statement()
        
        else:
            self.skip_statement()
            if self.match({TokenType.ELSE}):
                self.statement()

    
    
    def while_statement(self):
        if not self.match({TokenType.LEFT_PAREN}):
            cur_token = self.current()
            raise SyntaxError(f"Expected '(' after 'while' at line {cur_token.line}, column {cur_token.column}")
        start = self.cur
        condition = self.expression()
        if not self.match({TokenType.RIGHT_PAREN}):
            cur_token = self.current()
            raise SyntaxError(f"Expected ')' after condition at line {cur_token.line}, column {cur_token.column}")
        body = self.cur
        
        self.loops += 1
        try:
            while condition:
                try:
                    self.statement()
                except Break:
                    self.cur = body
                    break
                self.cur = start
                condition = self.expression()
                self.match({TokenType.RIGHT_PAREN})
        finally:
            self.loops -= 1
        
        self.skip_statement()
            


    def for_statement(self):
        if not self.match({TokenType.LEFT_PAREN}):
            cur_token = self.current()
            raise SyntaxError(f"Expected '(' after 'for' at line {cur_token.line}, column {cur_token.column}")
        
        self.variables.enter_block()
        try:
            if not self.match({TokenType.SEMICOLON}):
                if self.match({TokenType.VAR,
                    TokenType.INT,
                    TokenType.CHAR,
                    TokenType.STR,
                    TokenType.FLOAT,
                    TokenType.HEX,
                    TokenType.BIN}):
                    self.variable_declaration()
                else:
                    self.expression_statement()
            
            if self.match({TokenType.SEMICOLON}):
                is_condition = False
                condition = True
            else:
                condition_start = self.cur
                is_condition = True
                condition = self.expression_statement()
            
            if self.match({TokenType.RIGHT_PAREN}):
                is_increment = False
            else:
                increment_start = self.cur
                is_increment = True
                level = 1
                while level != 0 and not self.at_end():
                    if self.match({TokenType.LEFT_PAREN}):
                        level += 1
                    elif self.match({TokenType.RIGHT_PAREN}):
                        level -= 1
                    else:
                        self.advance()
                if level != 0:
                    cur_token = self.current()
                    raise SyntaxError(f"Expected ')' after for clauses at line {cur_token.line}, column {cur_token.column}")
            
            body = self.cur
            self.loops += 1
            try:
                while condition:
                    try:
                        self.cur = body
                        self.statement()
                    except Break:
                        break
                    if is_increment:
                        self.cur = increment_start
                        self.expression()
                    if is_condition:
                        self.cur = condition_start
                        condition = self.expression_statement()
            finally:
                self.loops -= 1
            
            self.cur = body
            self.skip_statement()
        finally:
            self.variables.exit_block()
            


    def break_statement(self):
        if not self.loops:
            cur_token = self.previous()
            raise SyntaxError(f"'break' outside loop at line {cur_token.line}, column {cur_token.column}")
        if not self.match({TokenType.SEMICOLON}) and not self.at_end():
            cur_token = self.current()
            raise SyntaxError(f"Expected ';' at line {cur_token.line}, column {cur_token.column}")
        raise Break()



    def skip_statement(self):
        if self.check(TokenType.LEFT_BRACE):
            self.skip_block()
        elif self.match({TokenType.IF}):
            if not self.match({TokenType.LEFT_PAREN}):
                cur_token = self.current()
                raise SyntaxError(f"Expected '(' after '{self.previous().lexeme}' at line {cur_token.line}, column {cur_token.column}")
            level = 1
            while level != 0 and not self.at_end():
                if self.match({TokenType.LEFT_PAREN}):
                    level += 1
                elif self.match({TokenType.RIGHT_PAREN}):
                    level -= 1
                else:
                    self.advance()
            if level != 0:
                cur_token = self.current()
                raise SyntaxError(f"Expected ')' after condition at line {cur_token.line}, column {cur_token.column}")
            self.skip_statement()
            if self.match({TokenType.ELSE}):
                self.skip_statement()
        elif self.match({TokenType.WHILE, TokenType.FOR}):
            if not self.match({TokenType.LEFT_PAREN}):
                cur_token = self.current()
                raise SyntaxError(f"Expected '(' after '{self.previous().lexeme}' at line {cur_token.line}, column {cur_token.column}")
            level = 1
            while level != 0 and not self.at_end():
                if self.match({TokenType.LEFT_PAREN}):
                    level += 1
                elif self.match({TokenType.RIGHT_PAREN}):
                    level -= 1
                else:
                    self.advance()
            if level != 0:
                cur_token = self.current()
                raise SyntaxError(f"Expected ')' after condition at line {cur_token.line}, column {cur_token.column}")
            self.skip_statement()
        else:
            while not self.match({TokenType.SEMICOLON}) and not self.at_end():
                self.advance()



    def skip_block(self):
        self.match({TokenType.LEFT_BRACE})
        
        level = 1
        while level != 0 and not self.at_end():
            if self.match({TokenType.LEFT_BRACE}):
                level += 1
            elif self.match({TokenType.RIGHT_BRACE}):
                level -= 1
            else:
                self.advance()
        
        if level != 0:
            cur_token = self.current()
            raise SyntaxError(f"Expected '}}' at line {cur_token.line}, column {cur_token.column}")
    
           
    def match(self, types: set[Token]):
        if self.tokens[self.cur].type in types:
            self.advance()
            return True
        return False



    def check(self, token_type: TokenType):
        if self.at_end(): return False
        return self.tokens[self.cur].type == token_type



    def advance(self):
        if not self.at_end(): self.cur += 1
        return self.previous()



    def previous(self):
        return self.tokens[self.cur - 1]
    
    
    
    def current(self):
            return self.tokens[self.cur]



    def at_end(self):
        return self.tokens[self.cur].type == TokenType.EOF