# HTML File Validator
A command-line program that reads an HTML file and checks it against the rules. It stops at the first problem and tells you which line it is on.
## How to run
```bash
python main.py samples/valid.html
python main.py samples/mismatch.html
```
You can add your own test files inside the samples folder and test it following the commands listed above.
If the file is fine it prints Valid HTML under the assignment rules. Otherwise it prints one line like:
```
Line 8: Expected </em>, found </p>
```
The samples/ folder has a valid page and a few broken ones to try.
 
## How it works
1. `tokenizer.py` walks through the text and cuts it into tokens: tags, text, comments and the doctype.
2. `validator.py` goes through the tokens. A stack (made using a singly lnked list) remembers which tags are still open, so closing tags have to arrive in the right order. 
3. `main.py` reads the file and prints the result.
 
`models.py` holds the small data types the other files share.
## Tests
```bash
python -m unittest
```
### Prepared by:
- Biruk Amanuel
- UGR/0008/17
- Section 1
 