import argparse
from how_to_use_interpreter import USE, HELP
from scanner import Scanner
from expression_parser import Expression_Parser
from interpreter import Interpreter
from variable import Variable_Stack



def main(file_name = None):
    scanner = Scanner()
    if file_name is None:
        args = retrieve_arguments()
        if len(args.filenames) == 0:
            scanner.compile_mode = False
            variables = Variable_Stack()
            try:
                while True:
                    user_input = input(">> ") 
                    error, message = perform_instruction(scanner, user_input, variables)
                    if error:
                        print(message)
            except KeyboardInterrupt:
                print("Exiting ...")
        
        elif len(args.filenames) == 2 and args.filenames[0] == '123.sab' and args.filenames[1] == '234.sab':
                print(USE)
        
        
        elif len(args.filenames) >= 1:
            error, message = compile_file(scanner, args.filenames[0], args.ast)
            if error:
                print(message)
    else:
        error, message = compile_file(scanner, file_name)
        if error:
            print(message)
    


def retrieve_arguments():
    parser = argparse.ArgumentParser(description=HELP)
    parser.add_argument("filenames", type=str, nargs="*", help="One or more files you want to compile")
    parser.add_argument("--ast", action="store_true", help="Print expression ASTs")
    return parser.parse_args()



def perform_instruction(scanner: Scanner, instruction: str, variables: Variable_Stack) -> list[bool, str]:
    try:
        scanner = Scanner()
        tokens = scanner.scan(instruction + ";")
        Interpreter(tokens, True, variables).parse()
    except Exception as e:
        return True, str(e)
    return False, ''



def compile_file(scanner: Scanner, file_name: str, print_ast: bool = False) -> list[bool, str]:
    try:
        with open(file_name, 'r') as file:
            tokens = scanner.scan(file.read())
            Interpreter(tokens, True, print_ast=print_ast).parse()
    except Exception as e:
        return True, str(e)
    return False, ''
    


if __name__ == '__main__':
    main()