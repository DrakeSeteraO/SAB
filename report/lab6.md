# Lab 6: Control Flow
**Language Name:** SAB (Subtract And Branch)

## By Drake Setera ##

## Overview and Design Choices

For Lab 6, I extended the SAB interpreter to support control flow statements (`if`, `else`, `while`, and `for`), I reused my logical operators (`&&` and `||`), and I implemented `break` statements for extra credit.

## if and while Statements

### Variable Declaration Without Braces
In SAB, variable declarations (`var`, `int`, `str`, etc.) are handled in `declaration()`, while `if_statement()` calls `statement()` for its body. Because `statement()` does not allow variable declarations directly, writing a variable declaration as the body of an `if` statement without `{}` is not allowed and raises a syntax error.

I made this design choice because of our in class discussion on how other languages handle the problem of variable declaration in a one line if.

### Handling the Dangling Else Problem
The dangling `else` problem happens when you have nested `if` statements without braces, like `if (a) if (b) print "1"; else print "2";`, where it could be unclear which `if` the `else` belongs to.

In SAB, an `else` always binds to the nearest preceding `if`. Because `if_statement()` recursively calls `self.statement()` to run the `if` body (and `skip_statement()` recursively skips nested `if`/`else` pairs when a branch isn't taken), the inner `if` greedily consumes the `else` right after its body before returning control to the outer `if`.

**Example:**
```text
if (TRUE) if (FALSE) print "inner"; else print "else attached to inner if";
```

**Equals**
```text
if (TRUE)
    if (FALSE)
        print "inner";
    else
        print "else attached to inner if";
```


## for Statements and Desugaring

Since SAB executes statements directly in `Interpreter`, `for_statement()` desugars the `for` loop at runtime into the exact same behavior as a `while` loop.


## Logical Operators

SAB uses C-style logical operators `&&` (and) and `||` (or) instead of the words `and` and `or`. In `EXPRESSION_PRECEDENCE`, `&&` has higher precedence than `||`, and both sit below comparisons (`==`, `!=`, `<`, `>`). They are evaluated by `bool_and()` and `bool_or()` in `src/operations.py`.

## Setup and Run Instructions

The SAB interpreter runs on standard Python 3 with no external packages needed.

**To run Interactive Mode (REPL):**
```bash
python src/SAB.py
```

**To run Source-File Mode with the Lab 6 tests:**
```bash
python src/SAB.py test/lab6/test1.sab
python src/SAB.py test/lab6/test2.sab
python src/SAB.py test/lab6/test3.sab
python src/SAB.py test/lab6/test4.sab
python src/SAB.py test/lab6/test5.sab
```

## Test Cases and Output

### Test Case 1: `if`, `else if`, `else`, and Single-Line `if`

**Source Input (`test/lab6/test1.sab`):**
```text
var x = 2;

if (x == 1) {
    print 1;
} else if (x == 2) {
    print 2;
} else {
    print 3;
}

x = 5;
if (x == 1) {
    print 1;
} else {
    print 0;
}

if (x == 5) print "yes";
if (x == 0) print "no";
```

**Expected Output:**
```text
2
0
yes
```

**Actual Program Output:**
![Test1 Output](lab6.1.png)

---

### Test Case 2: Logical `&&` and `||`

**Source Input (`test/lab6/test2.sab`):**
```text
var a = TRUE;
var b = FALSE;
var c = TRUE;

print a && b;
print a || b;
print (a && b) || c;

if (a && c) {
    print 1;
}

if (b || FALSE) {
    print 2;
} else {
    print 3;
}

if (b || c) print 4;
```

**Expected Output:**
```text
FALSE
TRUE
TRUE
1
3
4
```

**Actual Program Output:**
![Test2 Output](lab6.2.png)

---

### Test Case 3: `while` Loop and `break`

**Source Input (`test/lab6/test3.sab`):**
```text
var x = 0;

while (x < 10) {
    if (x == 4) {
        break;
    }
    print x;
    ++x;
}

print x;
```

**Expected Output:**
```text
0
1
2
3
4
```

**Actual Program Output:**
![Test3 Output](lab6.3.png)

---

### Test Case 4: `for` Loops (Standard and Infinite `for(;;)` with `break`)

**Source Input (`test/lab6/test4.sab`):**
```text
for (var i = 0; i < 5; i += 1) {
    print i;
}

var y = 0;
for (;;) {
    y += 3;
    if (y > 10) break;
    print y;
}
print y;
```

**Expected Output:**
```text
0
1
2
3
4
3
6
9
12
```

**Actual Program Output:**
![Test4 Output](lab6.4.png)

---

### Test Case 5: Syntax Errors (Parentheses, Declaration Without Braces, and `break` Outside Loop)

**Source Input (`test/lab6/test5.sab`):**
```text
if TRUE) print 1;
while (FALSE print 2;
for var i = 0; i < 3; i += 1) print i;
for (var i = 0; i < 3; i += 1 print i;
if (TRUE) var x = 1;
break;
```

**Expected Output:**
```text
Syntax Error: Expected '(' after 'if' at line 1, column 4
Syntax Error: Expected ')' after condition at line 2, column 14
Syntax Error: Expected '(' after 'for' at line 3, column 5
Syntax Error: Expected ')' after for clauses at line 4, column 38
Syntax Error: Expected a value at line 5, column 11
Syntax Error: 'break' outside loop at line 6, column 1
```

**Actual Program Output:**
![Test5 Output](lab6.5.png)

## Optional Extra Credit Features

**Feature: `break` Statement Inside Loops**

I implemented the `break;` statement so loops can exit early even when nested inside blocks and `if` statements.

* **Loop Tracking & Error Checking:** `Interpreter` tracks how many loops it is currently inside using `self.loops`. When `break_statement()` runs, if `self.loops == 0`, it raises a `SyntaxError`. Since break is a statement it also requires a `;` after `break`.
* **Runtime Exit & Scope Cleanup:** When inside a loop, `break_statement()` raises a custom `Break` exception. Because `block()` wraps its execution in a `finally: self.variables.exit_block()` and only catches `SyntaxError` and `ValueError`, raising `Break` automatically cleans up any nested block scopes inside the loop until the nearest enclosing `while_statement()` or `for_statement()` catches it.

## Known Limitations

Currently, `&&` and `||` evaluate both sides of the expression before combining them in `operations.py` rather than short-circuiting the right-hand side. Also, as noted in previous labs, column numbers on some syntax errors can occasionally be off by a character, though line numbers are accurate.