import sys
sys.path.insert(0, "agent")

from intent_parser import check_intent_clarity

TEST_CASES = [
    ("Block students and allow students on the exam server.", "unclear"),
    ("Don't block students from the exam server.", "unclear"),
    ("Allow the exam server to access students.", "unclear"),
    ("Block teachers from the exam server, not students.", "unclear"),
    ("Please let the portal and the exam server talk.", "clear"),
    ("Deny student access to the examination server.", "clear"),
    ("Block students from accessing the examination server, but allow teachers and the university portal.", "clear"),
    ("Block students from the exam server.", "clear"),
    ("Prevent students from reaching the exam server.", "clear"),
    ("Allow teachers to access the examination server.", "clear"),
    ("Restrict access to the server.", "unclear"),
    ("Block the exam server.", "unclear"),
    ("Block users from the exam server.", "unclear"),
    ("Do something about the network.", "unclear"),
    ("Students and teachers.", "unclear"),
    ("Make the exam server safe.", "unclear"),
]

passed = 0

for text, expected in TEST_CASES:
    result = check_intent_clarity(text)
    actual = "clear" if result is None else "unclear"
    ok = actual == expected
    passed += ok
    print("PASS" if ok else "FAIL", "|", expected, "|", text)

print(f"\n{passed}/{len(TEST_CASES)} passed")
