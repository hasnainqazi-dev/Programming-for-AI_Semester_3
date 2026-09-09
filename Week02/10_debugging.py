
# G1. Missing colon

#Correct the syntax error.
# i in range(5)
# print(i)

# Error: SyntaxError
# Cause: Missing colon (:) at the end of the 'for' loop header statement.
# Fix: Add a colon (:) after range(5).

for i in range(5):
    print(i)


# G2. Assignment and comparison

#Correct the condition.
#x = 5
#if x = 5:
#print(x)

# Error: SyntaxError
# Cause: Single equals sign (=) is an assignment operator, not a comparison operator.
# Fix: Replace '=' with double equals (==) to check for equality inside the 'if' condition.

x=5
if x==5:
    print(x)


# G3. Infinite loop

#Make the condition eventually become False.
#x = 0
#while x < 10:
 #print(x)
 
# Error: Infinite Loop / Logical Error
# Cause: 'x' is never updated inside the loop, so the condition 'x < 10' remains permanently True.
# Fix: Increment 'x' (e.g., x += 1) inside the loop body so it eventually reaches 10.

x=0
while x<10:
    print(x)
    x += 1