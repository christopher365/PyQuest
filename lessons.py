"""Training lessons: a short, interactive lesson per region, taken before its first quest.

Each lesson is a list of steps the player clicks through:
  read   - a short card (a few sentences, optional code)
  trace  - a step-by-step animation of the pattern on a tiny input (the player presses STEP)
  choice - a quiz: pick the right answer (predict the output, fill the blank, pick the Big-O...)
  teach  - "explain it back" in your own words; the Oracle gives feedback (or shows a model answer offline)

Trace frames: {"kind": "array"|"list"|"grid"|"tree", "cells": [...], "hi": [...], "ptr": {label: index},
               "mem": {"label": str, "items": [...]}, "note": str}
  array/list: cells is a flat list, hi/ptr are indexes. grid: cells is a list of rows, hi is [[r, c], ...].
  tree: cells is a level-order array (None = empty), hi are indexes into it.
Quiz examples avoid copying the region's quests, so the quests still have to be solved.
"""


def read(title, text, code=None):
    return {"type": "read", "title": title, "text": text, "code": code}


def trace(title, frames, intro=""):
    return {"type": "trace", "title": title, "intro": intro, "frames": frames}


def F(kind, cells, note, hi=(), ptr=None, mem=None):
    return {"kind": kind, "cells": cells, "note": note, "hi": list(hi), "ptr": ptr or {}, "mem": mem}


def choice(q, options, answer, explain, code=None, hint=None):
    """`hint` nudges after a wrong first guess; a second wrong guess reveals the answer and the explanation."""
    return {"type": "choice", "q": q, "code": code, "options": options, "answer": answer, "explain": explain, "hint": hint}


def teach(q, model):
    return {"type": "teach", "q": q, "model": model}


def M(label, items):
    return {"label": label, "items": items}


LESSONS = {}

# ---------------------------------------------------------------- prologue
LESSONS["prologue"] = {
    "title": "Prologue: How Fast Is Your Code?",
    "goal": "Learn Big-O, the one idea every quest is graded on.",
    "steps": [
        read("Why speed matters",
             "LeetCode runs your code on **huge** inputs, often 100,000 items or more.\n\n"
             "Code that works on 5 items can still fail with **Time Limit Exceeded**. "
             "**Big-O** describes how the number of steps grows as the input grows. "
             "It's how you tell, before you code, whether an idea is fast enough."),
        read("The Big-O ladder",
             "From fastest to slowest:\n\n"
             "- `O(1)`: same speed for any size (dict/set lookup, `nums[i]`)\n"
             "- `O(log n)`: cut the problem in half each step (binary search)\n"
             "- `O(n)`: one pass over the input\n"
             "- `O(n log n)`: sorting\n"
             "- `O(n^2)`: a loop inside a loop\n"
             "- `O(2^n)`: trying every combination\n\n"
             "**Rule of thumb:** a computer does about 100 million simple steps per second. "
             "With n = 100,000, `O(n^2)` is 10 billion steps: too slow.",
             ),
        trace("List vs set: find 42", [
            F("array", [4, 8, 15, 16, 23, 42], "`42 in my_list` checks items one by one. Step 1: is it 4? No.", hi=[0]),
            F("array", [4, 8, 15, 16, 23, 42], "Step 2: 8? No.", hi=[1]),
            F("array", [4, 8, 15, 16, 23, 42], "Steps 3, 4, 5: 15, 16, 23. Still no...", hi=[2, 3, 4]),
            F("array", [4, 8, 15, 16, 23, 42], "Step 6: found it! A list search is O(n): the bigger the list, the longer it takes.", hi=[5]),
            F("array", [4, 8, 15, 16, 23, 42], "A **set** hashes 42 and jumps straight to its slot: 1 step, no matter how big. That's O(1).",
              hi=[5], mem=M("my_set", ["hash(42) -> slot -> found"])),
        ], intro="Press STEP to watch Python look for 42."),
        choice("What's the Big-O of this code?", ["O(n)", "O(n^2)", "O(log n)", "O(1)"], 1,
               "A loop inside a loop: for each of the n values of i, j runs n times, so n × n steps.",
               code="for i in range(n):\n    for j in range(n):\n        total += i * j"),
        choice("Which check is O(1) on average?", ["x in my_list", "x in my_set", "my_list.index(x)", "sorted(nums)"], 1,
               "Sets and dicts use hashing, so membership is O(1) on average. A list has to scan: O(n)."),
        choice("What does this print?", ["4", "3", "2", "{1, 2, 3}"], 1,
               "set() removes duplicates: {3, 1, 2} has 3 items.", code="nums = [3, 1, 3, 2]\nprint(len(set(nums)))"),
        choice("n = 100,000. Your idea checks every pair (n^2 steps). Will it pass?",
               ["Yes, computers are fast", "No: about 10 billion steps is far too slow", "Only in Python 3.12"], 1,
               "100,000² = 10,000,000,000 steps. At ~100 million per second that's ~100 seconds. LeetCode allows about 1."),
        teach("In your own words: why is `x in my_set` faster than `x in my_list`?",
              "A list is checked item by item, so it takes longer as it grows (O(n)). A set hashes x to find its slot "
              "directly, so it takes about the same time at any size (O(1) on average)."),
    ],
}

# ---------------------------------------------------------------- arrays
LESSONS["arrays"] = {
    "title": "Training: Arrays & Hashing",
    "goal": "Trade a little memory for a lot of speed with set and dict.",
    "steps": [
        read("The big idea",
             "Most brute-force array ideas re-scan the list again and again: O(n^2).\n\n"
             "**Hashing** fixes that: as you walk the list once, **remember** what you've seen in a "
             "`set` or `dict`. Later questions like *have I seen this?* or *how many times?* become O(1)."),
        read("Your Python toolbox",
             "- `set()`: have I seen it? `x in seen`, `seen.add(x)`\n"
             "- `dict`: map a key to a value, e.g. a count or an index\n"
             "- `Counter(s)`: counts everything in one line\n"
             "- `defaultdict(list)`: group items under a key without `if key not in d` checks",
             code="from collections import Counter, defaultdict\n\nCounter(\"hello\")      # {'l': 2, 'h': 1, 'e': 1, 'o': 1}\n"
                  "groups = defaultdict(list)\ngroups[\"odd\"].append(3)  # no KeyError"),
        trace("First repeated letter in \"abcba\"", [
            F("array", list("abcba"), "Walk the string once. 'a': not in seen, add it.", hi=[0], mem=M("seen", ["a"])),
            F("array", list("abcba"), "'b': new, add it.", hi=[1], mem=M("seen", ["a", "b"])),
            F("array", list("abcba"), "'c': new, add it.", hi=[2], mem=M("seen", ["a", "b", "c"])),
            F("array", list("abcba"), "'b': already in seen (an O(1) check). First repeat found: 'b'. One pass, O(n).", hi=[3],
              mem=M("seen", ["a", "b ✔", "c"])),
        ], intro="Remember what you've seen instead of re-scanning."),
        choice("Fill the blank so this counts each letter:", ["get", "find", "index", "pop"], 0,
               "`d.get(key, 0)` returns the current count, or 0 if the key is new.",
               code='counts = {}\nfor ch in "banana":\n    counts[ch] = counts.___(ch, 0) + 1'),
        choice("What does this print?", ["2", "3", "1", "6"], 1,
               "Counter counts every letter: 'banana' has three a's.",
               code='from collections import Counter\nprint(Counter("banana")["a"])'),
        choice("You want to group words made of the same letters ('eat', 'tea', 'ate'). Which dict key works?",
               ["len(word)", "''.join(sorted(word))", "word[0]", "set(word)"], 1,
               "Sorting the letters gives the same key for all of them: 'aet'. A set would drop repeated letters, and "
               "length or first letter would mix unrelated words."),
        choice("Checking for duplicates with a set costs:", ["O(n) time, O(n) space", "O(n^2) time, O(1) space",
                                                            "O(1) time, O(1) space", "O(log n) time, O(n) space"], 0,
               "One pass (O(n) time) plus a set that may hold every item (O(n) space). Memory traded for speed."),
        teach("When should you reach for a set or a dict?",
              "When you'd otherwise re-scan the list to ask 'have I seen this?' or 'how many / where was it?'. Store what "
              "you've seen as you go so each check is O(1)."),
    ],
}

# ---------------------------------------------------------------- two pointers
LESSONS["two_pointers"] = {
    "title": "Training: Two Pointers",
    "goal": "Use two indexes that close in on the answer, in O(n) time and O(1) extra space.",
    "steps": [
        read("The big idea",
             "Put one pointer at each end (`l = 0`, `r = len(nums) - 1`) and move them toward each other.\n\n"
             "It works when the data is **sorted** or **symmetric** (like a palindrome): each comparison tells "
             "you which pointer to move. Every step moves a pointer, so it's O(n)."),
        trace("Sorted pair that sums to 13", [
            F("array", [1, 3, 4, 6, 9], "1 + 9 = 10. Too small. Moving r left would only shrink it, so move l right.",
              hi=[0, 4], ptr={"l": 0, "r": 4}),
            F("array", [1, 3, 4, 6, 9], "3 + 9 = 12. Still too small: move l.", hi=[1, 4], ptr={"l": 1, "r": 4}),
            F("array", [1, 3, 4, 6, 9], "4 + 9 = 13. Found it in 3 steps, no nested loop.", hi=[2, 4], ptr={"l": 2, "r": 4}),
        ], intro="The array is sorted, so the sum tells us which pointer to move."),
        choice("In a sorted array, the sum of nums[l] + nums[r] is too SMALL. What do you do?",
               ["l += 1", "r -= 1", "Restart both pointers", "Sort again"], 0,
               "Moving l right picks a bigger number (the array is sorted), so the sum grows."),
        choice("You can't use the same element twice. Which loop condition?", ["while l < r:", "while l <= r:", "while l != 0:"], 0,
               "With `l <= r` the pointers could meet and pair an element with itself."),
        choice("What does this print?", ["True", "False", "racecar"], 0,
               "The comprehension keeps only lowercase letters: 'racecar', which reads the same backwards.",
               code='s = "Race car"\nt = [c.lower() for c in s if c.isalnum()]\nprint(t == t[::-1])'),
        choice("Two pointers on an array of n items usually costs:", ["O(n) time, O(1) space", "O(n^2) time, O(n) space",
                                                                    "O(log n) time, O(1) space"], 0,
               "Each step moves a pointer inward, so at most n steps, and only two integers of extra memory."),
        teach("When do two pointers work, and how do you decide which one to move?",
              "When the input is sorted or symmetric. Compare the two ends and move the pointer whose move gets you "
              "closer to the goal, e.g. move l right to make a sum bigger."),
    ],
}

# ---------------------------------------------------------------- stack
LESSONS["stack"] = {
    "title": "Training: Stack",
    "goal": "Handle 'most recent first' problems with a Python list.",
    "steps": [
        read("The big idea",
             "A **stack** is last-in, first-out, like a pile of plates. In Python it's just a list:\n\n"
             "- `st.append(x)`: push\n- `st.pop()`: remove the top\n- `st[-1]`: look at the top\n\n"
             "Use it when the **most recent** unfinished thing matters: matching brackets, undo, or "
             "*the next bigger value* (a **monotonic stack** that stays sorted)."),
        trace('Do the brackets in "([)]" match?', [
            F("array", list("([)]"), "'(' opens: push it.", hi=[0], mem=M("stack", ["("])),
            F("array", list("([)]"), "'[' opens: push it.", hi=[1], mem=M("stack", ["(", "["])),
            F("array", list("([)]"), "')' closes. The top is '[', which doesn't match ')'. Invalid!", hi=[2],
              mem=M("stack", ["(", "[ ✘"])),
        ], intro="Every closer must match the most recent opener: that's the top of the stack."),
        choice("What does this print?", ["[1, 3]", "[1, 2, 3]", "[3]", "[2, 3]"], 0,
               "Push 1, push 2, pop removes 2 (the top), then push 3.",
               code="st = []\nst.append(1)\nst.append(2)\nst.pop()\nst.append(3)\nprint(st)"),
        choice("How do you look at the top WITHOUT removing it?", ["st[-1]", "st[0]", "st.pop()", "st.top()"], 0,
               "Index -1 is the last item. Python lists have no .top()."),
        choice("Why write `if st and st[-1] == '(':` instead of just `if st[-1] == '(':`?",
               ["To avoid an IndexError when the stack is empty", "It's faster", "Python requires it"], 0,
               "`st[-1]` crashes on an empty list. `st and ...` short-circuits first."),
        choice("'For each day, how many days until a warmer one?' Which tool fits?",
               ["A stack of indexes, kept in decreasing temperature order", "A set", "Sorting the temperatures"], 0,
               "A monotonic stack holds days still waiting for a warmer day; each new day pops the colder ones it answers. O(n)."),
        teach("When does a stack fit a problem?",
              "When you need the most recent unfinished item first: matching pairs like brackets, undoing steps, or "
              "finding the next greater/smaller element with a monotonic stack."),
    ],
}

# ---------------------------------------------------------------- sliding window
LESSONS["sliding_window"] = {
    "title": "Training: Sliding Window",
    "goal": "Scan contiguous subarrays and substrings in one pass.",
    "steps": [
        read("The big idea",
             "Keywords: **contiguous** subarray or **substring**, *longest*, *shortest*, *at most k*.\n\n"
             "Keep a window `[l, r]`. Grow it by moving `r`; when it breaks the rule, shrink it by moving `l`. "
             "Each item enters once and leaves once, so it's O(n), not O(n^2)."),
        trace("Biggest sum of 3 neighbours in [2, 1, 5, 1, 3, 2]", [
            F("array", [2, 1, 5, 1, 3, 2], "First window: 2 + 1 + 5 = 8.", hi=[0, 1, 2], ptr={"l": 0, "r": 2},
              mem=M("sum / best", ["8", "8"])),
            F("array", [2, 1, 5, 1, 3, 2], "Slide: add 1, drop 2: 7. No full recount needed.", hi=[1, 2, 3],
              ptr={"l": 1, "r": 3}, mem=M("sum / best", ["7", "8"])),
            F("array", [2, 1, 5, 1, 3, 2], "Add 3, drop 1: 9. New best!", hi=[2, 3, 4], ptr={"l": 2, "r": 4},
              mem=M("sum / best", ["9", "9"])),
            F("array", [2, 1, 5, 1, 3, 2], "Add 2, drop 5: 6. Best stays 9. One pass, O(n).", hi=[3, 4, 5],
              ptr={"l": 3, "r": 5}, mem=M("sum / best", ["6", "9"])),
        ], intro="Slide the window: add the new item, remove the old one."),
        choice("Which phrase in a problem hints at a sliding window?",
               ["'contiguous subarray' or 'substring'", "'any subset'", "'sorted array'", "'tree'"], 0,
               "Windows only work on items that sit next to each other."),
        choice("Fill the blank to slide a window of size k forward:", ["k", "1", "l", "r"], 0,
               "The item leaving the window is k places behind the new one.",
               code="total += nums[r] - nums[r - ___]"),
        choice("What does this print?", ["bca", "abc", "bcab", "cab"], 0,
               "Slicing [1:4] takes indexes 1, 2 and 3.", code='s = "abcabc"\nprint(s[1:4])'),
        choice("There's a `while` loop inside the `for` loop. Why is it still O(n)?",
               ["Each item is added once and removed once in total", "Python optimizes nested loops",
                "It isn't, it's O(n^2)"], 0,
               "l only moves forward, so across the whole run the inner loop runs at most n times."),
        teach("Describe the sliding-window recipe in your own words.",
              "Move r to add items to a window over contiguous elements; while the window breaks the rule, move l to "
              "remove items. Track the best window as you go: O(n), since each item enters and leaves once."),
    ],
}

# ---------------------------------------------------------------- binary search
LESSONS["binary_search"] = {
    "title": "Training: Binary Search",
    "goal": "Halve the search space every step: O(log n).",
    "steps": [
        read("The big idea",
             "If the data is **sorted** (or a yes/no condition flips only once), check the middle and throw away "
             "the half that can't hold the answer.\n\n"
             "A million items take only ~20 steps. You can even binary-search the **answer**: *what's the smallest "
             "speed that works?*"),
        trace("Find 23", [
            F("array", [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], "mid = (0 + 9) // 2 = 4 → 16. 16 < 23, so drop the left half.",
              hi=[4], ptr={"l": 0, "m": 4, "r": 9}),
            F("array", [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], "l = 5. mid = 7 → 56. 56 > 23, so drop the right half.",
              hi=[7], ptr={"l": 5, "m": 7, "r": 9}),
            F("array", [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], "r = 6. mid = 5 → 23. Found in 3 steps instead of 6.",
              hi=[5], ptr={"l": 5, "m": 5, "r": 6}),
        ], intro="Each check throws away half of what's left."),
        choice("Fill the blank:", ["//", "/", "%", "**"], 0,
               "`//` is integer division. `/` gives a float, which can't be a list index.",
               code="mid = (l + r) ___ 2"),
        choice("About how many steps does binary search need for 1,000,000 sorted items?", ["20", "1,000", "500,000", "1,000,000"], 0,
               "2^20 ≈ 1,000,000, so halving 20 times gets you down to one item."),
        choice("What does this print?", ["1", "2", "0", "3"], 0,
               "bisect_left returns the first position where 3 could be inserted: before the existing 3s, index 1.",
               code="import bisect\nprint(bisect.bisect_left([1, 3, 3, 5], 3))"),
        choice("'Find the minimum eating speed that finishes all the bananas in h hours.' What do you binary search over?",
               ["The possible speeds (the answer itself)", "The banana piles", "The hours"], 0,
               "Faster always works if slower works, so the yes/no flips once: binary search the speed."),
        teach("What has to be true about a problem before you can use binary search?",
              "You need something sorted or monotonic: checking the middle must tell you which half can be thrown "
              "away. Then each step halves the search, O(log n)."),
    ],
}

# ---------------------------------------------------------------- linked list
LESSONS["linked_list"] = {
    "title": "Training: Linked List",
    "goal": "Rewire pointers safely with dummy nodes and fast/slow pointers.",
    "steps": [
        read("The big idea",
             "A linked list is a chain of nodes: each has `.val` and `.next`. There's no `nums[i]`; you walk it.\n\n"
             "Three tricks solve most problems:\n\n"
             "- **Save `next` before you rewire** a pointer\n"
             "- A **dummy** head node removes empty-list edge cases\n"
             "- **Fast/slow pointers**: fast moves 2, slow moves 1, to find the middle or detect a cycle",
             code="class ListNode:\n    def __init__(self, val=0, next=None):\n        self.val = val\n        self.next = next"),
        trace("Find the middle of a 5-node list", [
            F("list", [1, 2, 3, 4, 5], "Both start at the head.", ptr={"slow": 0, "fast": 0}),
            F("list", [1, 2, 3, 4, 5], "slow moves 1, fast moves 2.", hi=[1], ptr={"slow": 1, "fast": 2}),
            F("list", [1, 2, 3, 4, 5], "Again. fast is at the end, so slow is at the middle: 3. One pass, no length count.",
              hi=[2], ptr={"slow": 2, "fast": 4}),
        ], intro="fast covers twice the distance, so when it finishes, slow is halfway."),
        choice("Fill the blank to start building a new list:", ["dummy", "None", "head", "ListNode()"], 0,
               "tail starts at the dummy; you attach nodes to tail.next and return dummy.next at the end.",
               code="dummy = ListNode(0)\ntail = ___"),
        choice("List 1→2→3, and `a` is the node 1. After `a.next = a.next.next`, the list is:",
               ["1→3", "1→2", "2→3", "3"], 0,
               "Node 1 now points past node 2, so 2 is skipped (that's how you delete a node)."),
        choice("How can you detect a cycle with O(1) extra memory?",
               ["Fast and slow pointers: if they ever meet, there's a cycle", "Count the nodes", "Sort the list"], 0,
               "In a loop, the fast pointer laps the slow one and they meet (Floyd's algorithm)."),
        choice("When reversing a list, why save `nxt = cur.next` first?",
               ["After `cur.next = prev` you'd lose the rest of the list", "It's faster", "Python requires it"], 0,
               "Rewiring cur.next destroys your only link forward, so keep a copy first."),
        teach("Name two linked-list tricks and when you'd use each.",
              "A dummy head node avoids special cases when building or deleting at the front. Fast/slow pointers find "
              "the middle or detect a cycle in one pass with O(1) memory."),
    ],
}

# ---------------------------------------------------------------- trees
LESSONS["trees"] = {
    "title": "Training: Trees",
    "goal": "Think recursively: solve for the children, then combine.",
    "steps": [
        read("The big idea",
             "Each `TreeNode` has `.val`, `.left` and `.right`. Most tree problems are short recursions:\n\n"
             "1. **Base case**: `if not root: return ...` (an empty tree)\n"
             "2. Ask the left and right subtrees for their answers\n"
             "3. Combine them with the current node\n\n"
             "**DFS** goes deep (recursion). **BFS** goes level by level (`deque`). In a **BST**, "
             "left < node < right.",
             code="def count(root):\n    if not root:\n        return 0\n    return 1 + count(root.left) + count(root.right)"),
        trace("Sum all values with DFS", [
            F("tree", [1, 2, 3, 4, 5], "Start at 1. Ask its left subtree first.", hi=[0]),
            F("tree", [1, 2, 3, 4, 5], "At 2: its children 4 and 5 are leaves. They return 4 and 5.", hi=[3, 4]),
            F("tree", [1, 2, 3, 4, 5], "2 returns 2 + 4 + 5 = 11.", hi=[1]),
            F("tree", [1, 2, 3, 4, 5], "3 is a leaf: returns 3.", hi=[2]),
            F("tree", [1, 2, 3, 4, 5], "Root combines: 1 + 11 + 3 = 15. Every node visited once: O(n).", hi=[0]),
        ], intro="Each node trusts its children's answers and adds its own."),
        choice("Why do tree recursions start with `if not root: return ...`?",
               ["An empty subtree (None) needs an answer too, or the code crashes", "To make it faster",
                "To skip the root"], 0,
               "Leaves have None children. Without a base case you'd call None.left and crash."),
        choice("You need the nodes level by level (row 1, then row 2...). Use:", ["BFS with collections.deque", "DFS recursion",
                                                                               "Sorting", "A stack only"], 0,
               "BFS pops from the front of a queue, so it finishes each level before the next."),
        choice("What order does an in-order traversal (left, node, right) of a BST visit values in?",
               ["Sorted ascending", "Random", "Sorted descending", "Level by level"], 0,
               "Everything left is smaller and everything right is bigger, so left-node-right visits them in order."),
        choice("Recursion depth on a tree of height h uses how much stack memory?", ["O(h)", "O(1)", "O(n^2)"], 0,
               "Each unfinished call waits on the stack, at most one per level."),
        teach("Explain how to solve a tree problem recursively.",
              "Handle the empty tree as a base case, recursively get the answers for the left and right subtrees, then "
              "combine them with the current node's value."),
    ],
}

# ---------------------------------------------------------------- tries
LESSONS["tries"] = {
    "title": "Training: Tries",
    "goal": "Store words letter by letter for instant prefix lookups.",
    "steps": [
        read("The big idea",
             "A **trie** (prefix tree) stores words one letter per level. Words that share a prefix share a path.\n\n"
             "Each node has `children` (a dict of letter → node) and `end` (does a word stop here?). "
             "Insert and search take O(length of the word), no matter how many words are stored.",
             code="class TrieNode:\n    def __init__(self):\n        self.children = {}\n        self.end = False"),
        trace('Insert "car", then "cat"', [
            F("array", list("car"), "Insert 'car': root → c → a → r. Mark r as the end of a word.", hi=[0, 1, 2],
              mem=M("trie", ["c → a → r*"])),
            F("array", list("cat"), "Insert 'cat': 'c' and 'a' already exist, so reuse them.", hi=[0, 1],
              mem=M("trie", ["c → a → r*"])),
            F("array", list("cat"), "Only 't' is new. Both words now share the 'ca' path.", hi=[2],
              mem=M("trie", ["c → a → r*", "        ↳ t*"])),
        ], intro="Shared prefixes are stored once."),
        choice("Fill the blank to walk (and create) the path for a word:", ["TrieNode()", "None", "{}", "ch"], 0,
               "setdefault returns the existing child, or inserts a new empty node.",
               code="node = root\nfor ch in word:\n    node = node.children.setdefault(ch, ___)\nnode.end = True"),
        choice("Why use a trie instead of a set of words for 'does any word start with \"app\"?'",
               ["The trie walks 3 letters; a set would need to check every word", "Sets can't hold strings",
                "Tries use less code"], 0,
               "A set answers 'is this exact word here?' in O(1), but prefixes would need a scan of every word."),
        choice("The trie holds 'apple'. Why is `search('app')` False even though the path exists?",
               ["The 'p' node isn't marked end=True", "Tries can't store short words", "'app' is misspelled"], 0,
               "The end flag separates a full word from a prefix."),
        teach("When would you use a trie?",
              "When a problem asks about prefixes, such as autocomplete or 'starts with', or searches many words "
              "letter by letter. Each lookup costs O(word length)."),
    ],
}

# ---------------------------------------------------------------- heap
LESSONS["heap"] = {
    "title": "Training: Heap / Priority Queue",
    "goal": "Always grab the smallest (or largest) item fast with heapq.",
    "steps": [
        read("The big idea",
             "A **heap** keeps the smallest item at `h[0]`. Push and pop take O(log n).\n\n"
             "Python's `heapq` is a **min-heap**. For a max-heap, push negative numbers. "
             "For the **top k** of a stream, keep a heap of size k.",
             code="import heapq\nh = []\nheapq.heappush(h, 5)\nheapq.heappop(h)      # smallest\nheapq.heappush(h, -x)  # max-heap trick"),
        trace("Push 5, 3, 8, 1 into a min-heap", [
            F("tree", [5], "Push 5: it's the root."),
            F("tree", [3, 5], "Push 3: it's smaller than its parent 5, so they swap.", hi=[0]),
            F("tree", [3, 5, 8], "Push 8: bigger than its parent 3, so it stays.", hi=[2]),
            F("tree", [3, 1, 8, 5], "Push 1: it lands under 5, swaps up past 5...", hi=[1]),
            F("tree", [1, 3, 8, 5], "...and past 3. Smallest is on top. Each swap climbs a level: O(log n).", hi=[0]),
        ], intro="A heap is a tree stored in a list; small items bubble up."),
        choice("What does this print?", ["1", "5", "4", "[1, 4, 5]"], 0,
               "heapify arranges the list into a min-heap; heappop returns the smallest.",
               code="import heapq\nh = [5, 1, 4]\nheapq.heapify(h)\nprint(heapq.heappop(h))"),
        choice("Python only has a min-heap. How do you get the LARGEST item first?",
               ["Push -x and negate when you pop", "Use heapq.maxpop", "Sort descending first"], 0,
               "Negating flips the order: the biggest number becomes the smallest."),
        choice("Keeping the k largest of n numbers in a min-heap of size k costs:", ["O(n log k)", "O(n^2)", "O(k)", "O(log n)"], 0,
               "n pushes/pops on a heap that never grows past k."),
        teach("When is a heap the right tool?",
              "When you repeatedly need the smallest or largest item while items keep changing, like top-k, "
              "merging sorted lists or scheduling. Push and pop are O(log n)."),
    ],
}

# ---------------------------------------------------------------- backtracking
LESSONS["backtracking"] = {
    "title": "Training: Backtracking",
    "goal": "Try every choice, undo it, try the next.",
    "steps": [
        read("The big idea",
             "Backtracking explores every option by building an answer step by step:\n\n"
             "1. **Choose**: add an item to `path`\n2. **Explore**: recurse\n3. **Un-choose**: `path.pop()`\n\n"
             "Save results with `path[:]` (a copy), or the later pops will empty them.",
             code="def dfs(i, path):\n    if i == len(nums):\n        res.append(path[:])\n        return\n"
                  "    path.append(nums[i]); dfs(i + 1, path); path.pop()   # take it\n    dfs(i + 1, path)                                    # skip it"),
        trace("All subsets of [1, 2]", [
            F("array", [1, 2], "Take 1.", hi=[0], mem=M("path / results", ["[1]", "—"])),
            F("array", [1, 2], "Take 2. End reached: save [1, 2].", hi=[0, 1], mem=M("path / results", ["[1, 2]", "[1,2]"])),
            F("array", [1, 2], "Undo 2 (pop) and skip it: save [1].", hi=[0], mem=M("path / results", ["[1]", "[1,2] [1]"])),
            F("array", [1, 2], "Undo 1 and skip it. Take 2: save [2].", hi=[1], mem=M("path / results", ["[2]", "[1,2] [1] [2]"])),
            F("array", [1, 2], "Skip both: save []. 4 subsets = 2^2.", mem=M("path / results", ["[]", "[1,2] [1] [2] []"])),
        ], intro="Every item is either taken or skipped."),
        choice("Why `res.append(path[:])` instead of `res.append(path)`?",
               ["path keeps changing; without a copy every result ends up the same (empty) list", "It's faster",
                "path[:] sorts the list"], 0,
               "Appending `path` stores a reference to one list that later pops empty out."),
        choice("Fill the blank to undo the choice:", ["pop", "clear", "sort", "copy"], 0,
               "Un-choose the last item so the next branch starts clean.",
               code="path.append(x)\ndfs(i + 1, path)\npath.___()"),
        choice("What does this print?", ["4", "2", "8", "3"], 0,
               "Two positions, two letters each: 2 × 2 = 4 strings.",
               code='res = []\ndef go(i, path):\n    if i == 2:\n        res.append(path)\n        return\n'
                    '    go(i + 1, path + "a")\n    go(i + 1, path + "b")\ngo(0, "")\nprint(len(res))'),
        choice("How many subsets does a set of n items have?", ["2^n", "n^2", "n!", "n"], 0,
               "Each item is in or out: 2 choices, n times. That's why backtracking is often O(2^n)."),
        teach("Explain the choose / explore / un-choose template.",
              "Add a choice to the path, recurse to explore everything that follows from it, then remove it so the next "
              "option starts from the same state. Save copies of complete paths."),
    ],
}

# ---------------------------------------------------------------- graphs
LESSONS["graphs"] = {
    "title": "Training: Graphs",
    "goal": "Explore connected things with BFS/DFS and a visited set.",
    "steps": [
        read("The big idea",
             "A graph is nodes plus edges. Store it as an **adjacency list**: `graph[node] = [neighbours]`. "
             "A grid is a graph too: each cell connects to its 4 neighbours.\n\n"
             "Explore with **DFS** (recursion) or **BFS** (`deque`, gives shortest paths when edges are unweighted). "
             "Always keep a **visited** set, or you'll loop forever.",
             code="from collections import defaultdict\ngraph = defaultdict(list)\nfor a, b in edges:\n    graph[a].append(b)\n    graph[b].append(a)"),
        trace("Flood-fill the land connected to the top-left cell", [
            F("grid", [[1, 1, 0, 0], [0, 1, 0, 1], [0, 0, 0, 1]], "Start at (0,0): land. Mark it visited.", hi=[[0, 0]]),
            F("grid", [[1, 1, 0, 0], [0, 1, 0, 1], [0, 0, 0, 1]], "Visit its land neighbour (0,1).", hi=[[0, 0], [0, 1]]),
            F("grid", [[1, 1, 0, 0], [0, 1, 0, 1], [0, 0, 0, 1]], "From (0,1), go down to (1,1). No more land is reachable: one connected group of 3.",
              hi=[[0, 0], [0, 1], [1, 1]]),
            F("grid", [[1, 1, 0, 0], [0, 1, 0, 1], [0, 0, 0, 1]], "The cells on the right aren't connected, so a new search would start there. Each cell is visited once: O(rows × cols).",
              hi=[[1, 3], [2, 3]]),
        ], intro="Spread to neighbours until nothing new is reachable."),
        choice("Why keep a `visited` set?", ["Without it, you bounce between neighbours forever", "To sort the nodes",
                                             "It makes the graph directed"], 0,
               "A→B→A→B... Graphs can have cycles, so remember where you've been."),
        choice("Fill in the 4th direction:", ["(0, -1)", "(1, 1)", "(-1, -1)", "(0, 0)"], 0,
               "Down, up, right, left: (1,0), (-1,0), (0,1), (0,-1).",
               code="for dr, dc in [(1, 0), (-1, 0), (0, 1), ___]:"),
        choice("Fewest steps from start to exit in a maze (every step costs the same). Use:", ["BFS", "DFS", "Binary search", "A heap of size 1"], 0,
               "BFS explores in rings of distance 1, 2, 3..., so the first time it reaches the exit is the shortest path."),
        choice("'Can you take every course, given its prerequisites?' This is really asking:",
               ["Does the directed graph have a cycle? (topological sort)", "How many nodes are there?",
                "What's the shortest path?"], 0,
               "A cycle of prerequisites can never be completed. Topological sort finds an order or proves there's a cycle."),
        teach("How do you explore a graph without getting stuck in a loop?",
              "Build an adjacency list, then run BFS or DFS from a start node, marking nodes in a visited set and only "
              "moving to unvisited neighbours. BFS gives shortest paths when every edge costs the same."),
    ],
}

# ---------------------------------------------------------------- 1-D DP
LESSONS["dp1"] = {
    "title": "Training: 1-D Dynamic Programming",
    "goal": "Solve each small subproblem once and reuse the answer.",
    "steps": [
        read("The big idea",
             "If a brute-force recursion solves the **same subproblem many times**, store the answers. That's DP.\n\n"
             "Three questions:\n\n"
             "1. **State**: what does `dp[i]` mean?\n2. **Recurrence**: how does `dp[i]` use smaller answers?\n"
             "3. **Base case**: the smallest answers you already know\n\n"
             "Top-down: recursion plus `@cache`. Bottom-up: fill a list from the start."),
        trace("Fibonacci, bottom-up", [
            F("array", [0, 1, "", "", "", "", ""], "Base cases: dp[0] = 0, dp[1] = 1.", hi=[0, 1]),
            F("array", [0, 1, 1, "", "", "", ""], "dp[2] = dp[1] + dp[0] = 1.", hi=[2]),
            F("array", [0, 1, 1, 2, 3, "", ""], "dp[3] = 2, dp[4] = 3. Each uses the two before it.", hi=[3, 4]),
            F("array", [0, 1, 1, 2, 3, 5, 8], "dp[6] = 8. Each value computed once: O(n), instead of the O(2^n) naive recursion.", hi=[6]),
        ], intro="Build the answers from small to big."),
        choice("What does this print?", ["55", "89", "34", "10"], 0,
               "Fibonacci: 0 1 1 2 3 5 8 13 21 34 55. f(10) = 55, and @cache makes it instant.",
               code="from functools import cache\n\n@cache\ndef f(n):\n    return n if n < 2 else f(n - 1) + f(n - 2)\n\nprint(f(10))"),
        choice("Plain recursive Fibonacci (no cache) is about:", ["O(2^n)", "O(n)", "O(log n)", "O(n^2)"], 0,
               "Each call makes two more calls, so the work doubles every level. With @cache it drops to O(n)."),
        choice("In most 1-D DP problems, dp[i] means:",
               ["The best answer for the first i items (or for a subarray ending at i)", "The i-th input value",
                "How many loops ran"], 0,
               "Pin down the state in words before writing the recurrence."),
        choice("Fill the blank: min coins to make `amount`, coin values in `coins`:", ["dp[a - c] + 1", "dp[a] + c", "dp[c] - 1", "a // c"], 0,
               "Use one coin c, then you still need the best answer for a - c.",
               code="for a in range(1, amount + 1):\n    for c in coins:\n        if c <= a:\n            dp[a] = min(dp[a], ___)"),
        teach("How do you recognize and set up a DP problem?",
              "If a recursion re-solves the same subproblems (count the ways, min/max cost), define what dp[i] means, "
              "write how it comes from smaller answers, set base cases, and compute each one once."),
    ],
}

# ---------------------------------------------------------------- intervals
LESSONS["intervals"] = {
    "title": "Training: Intervals",
    "goal": "Sort by start time, then sweep and merge.",
    "steps": [
        read("The big idea",
             "Interval problems (meetings, ranges) almost always start the same way: **sort by start**.\n\n"
             "Then walk them in order. The next interval overlaps the last one if `next.start <= last.end`. "
             "Merge by stretching the end: `last[1] = max(last[1], next[1])`.",
             code="intervals.sort(key=lambda x: x[0])"),
        trace("Merge [1,3] [2,6] [8,10] [9,12]", [
            F("array", ["[1,3]", "[2,6]", "[8,10]", "[9,12]"], "Sorted already. Start with [1,3].", hi=[0], mem=M("merged", ["[1,3]"])),
            F("array", ["[1,3]", "[2,6]", "[8,10]", "[9,12]"], "2 ≤ 3: overlap. Stretch the end to 6.", hi=[1], mem=M("merged", ["[1,6]"])),
            F("array", ["[1,3]", "[2,6]", "[8,10]", "[9,12]"], "8 > 6: no overlap. Start a new interval.", hi=[2],
              mem=M("merged", ["[1,6]", "[8,10]"])),
            F("array", ["[1,3]", "[2,6]", "[8,10]", "[9,12]"], "9 ≤ 10: overlap. Stretch to 12. Sorting costs O(n log n), the sweep O(n).",
              hi=[3], mem=M("merged", ["[1,6]", "[8,12]"])),
        ], intro="After sorting, overlaps can only happen with the last merged interval."),
        choice("Fill the blank to sort intervals by their start:", ["0", "1", "-1", "len(x)"], 0,
               "x[0] is the start.", code="intervals.sort(key=lambda x: x[___])"),
        choice("Intervals are sorted by start. `a` comes before `b`. They overlap when:", ["b[0] <= a[1]", "a[0] <= b[0]",
                                                                                         "b[1] <= a[0]", "a[1] == b[1]"], 0,
               "b starts before a ends."),
        choice("What does this print?", ["[1, 2]", "[5, 6]", "[3, 4]"], 0,
               "Lists sort by their first item (then second), so [1, 2] comes first.",
               code="print(sorted([[5, 6], [1, 2], [3, 4]])[0])"),
        teach("What's the standard first step for interval problems, and why?",
              "Sort by start time. Then any overlap can only be with the last interval you kept, so one sweep can "
              "merge or count them."),
    ],
}

# ---------------------------------------------------------------- greedy
LESSONS["greedy"] = {
    "title": "Training: Greedy",
    "goal": "Make the best local choice, when you can prove it's safe.",
    "steps": [
        read("The big idea",
             "Greedy algorithms make the choice that looks best **right now** and never go back. "
             "They're fast (often O(n) or O(n log n)), but only correct when a local choice can't hurt later.\n\n"
             "**Kadane's algorithm** for the best subarray sum: if your running sum goes negative, drop it and restart."),
        trace("Best subarray sum in [2, -5, 3, 4, -1]", [
            F("array", [2, -5, 3, 4, -1], "cur = 2, best = 2.", hi=[0], mem=M("cur / best", ["2", "2"])),
            F("array", [2, -5, 3, 4, -1], "-5: cur = max(-5, 2 - 5) = -3. Negative, so it's dead weight.", hi=[1],
              mem=M("cur / best", ["-3", "2"])),
            F("array", [2, -5, 3, 4, -1], "3: max(3, -3 + 3) = 3. Restart here.", hi=[2], mem=M("cur / best", ["3", "3"])),
            F("array", [2, -5, 3, 4, -1], "4: cur = 7. New best.", hi=[3], mem=M("cur / best", ["7", "7"])),
            F("array", [2, -5, 3, 4, -1], "-1: cur = 6. Best stays 7 ([3, 4]). One pass: O(n).", hi=[4], mem=M("cur / best", ["6", "7"])),
        ], intro="Keep the running sum only while it helps."),
        choice("Fill the blank in Kadane's algorithm:", ["+", "-", "*", "max"], 0,
               "Either start fresh at x, or extend the current run by adding x.",
               code="cur = max(x, cur ___ x)\nbest = max(best, cur)"),
        choice("Coins [1, 3, 4], make 6 with the fewest coins. 'Always take the biggest coin' gives 4+1+1 (3 coins). Optimal?",
               ["No: 3+3 uses 2 coins, so this needs DP", "Yes, greedy is always optimal", "It's impossible"], 0,
               "A counterexample proves greedy wrong. When it fails, reach for DP."),
        choice("'Can you reach the last index of a jump array?' The greedy idea:",
               ["Track the farthest index reachable so far", "Try every jump order", "Sort the jumps"], 0,
               "If you ever stand past the farthest reach, you're stuck; otherwise keep extending it. O(n)."),
        teach("When can you trust a greedy choice?",
              "When taking the locally best option can never block a better overall answer, which you check by trying "
              "to find a counterexample. If one exists, use DP instead."),
    ],
}

# ---------------------------------------------------------------- advanced graphs
LESSONS["adv_graphs"] = {
    "title": "Training: Advanced Graphs",
    "goal": "Find shortest paths on weighted graphs with Dijkstra.",
    "steps": [
        read("The big idea",
             "When edges have **different costs**, BFS isn't enough. **Dijkstra's algorithm** uses a heap to always "
             "expand the closest unvisited node next.\n\n"
             "Store `(distance, node)` tuples in the heap. Total cost: O(E log V).",
             code="import heapq\ndist = {start: 0}\nh = [(0, start)]\nwhile h:\n    d, u = heapq.heappop(h)\n    for v, w in graph[u]:\n"
                  "        if d + w < dist.get(v, float('inf')):\n            dist[v] = d + w\n            heapq.heappush(h, (d + w, v))"),
        trace("Distances from A (edges: A-B 1, A-C 4, B-C 2, C-D 1)", [
            F("array", ["A:0", "B:∞", "C:∞", "D:∞"], "Pop A (distance 0). Update B = 1 and C = 4.", hi=[0],
              mem=M("heap", ["(1,B)", "(4,C)"])),
            F("array", ["A:0", "B:1", "C:4", "D:∞"], "Pop B (1). Through B, C costs 1 + 2 = 3 < 4. Update C = 3.", hi=[1],
              mem=M("heap", ["(3,C)", "(4,C)"])),
            F("array", ["A:0", "B:1", "C:3", "D:∞"], "Pop C (3). D = 3 + 1 = 4.", hi=[2], mem=M("heap", ["(4,C)", "(4,D)"])),
            F("array", ["A:0", "B:1", "C:3", "D:4"], "The old (4,C) entry is stale: skip it. Pop D. Done.", hi=[3], mem=M("heap", ["—"])),
        ], intro="The heap always hands you the closest node."),
        choice("Why does Dijkstra use a min-heap?", ["To always expand the closest unvisited node next", "To sort the edges",
                                                     "To detect cycles"], 0,
               "Once the closest node is popped, its distance can't get any shorter."),
        choice("What does this print?", ["(2, 'B')", "(5, 'A')", "2", "B"], 0,
               "Tuples compare by their first item, so the smallest distance comes out first.",
               code="import heapq\nh = []\nheapq.heappush(h, (5, 'A'))\nheapq.heappush(h, (2, 'B'))\nprint(heapq.heappop(h))"),
        choice("Dijkstra can give WRONG answers when:", ["Some edges have negative weights", "The graph has cycles",
                                                         "There are more than 100 nodes"], 0,
               "A negative edge could make a 'finished' node cheaper later. Use Bellman-Ford there."),
        teach("When do you need Dijkstra instead of BFS?",
              "When edges have different non-negative weights. A min-heap of (distance, node) always expands the "
              "closest node next, so its distance is final once it's popped."),
    ],
}

# ---------------------------------------------------------------- 2-D DP
LESSONS["dp2"] = {
    "title": "Training: 2-D Dynamic Programming",
    "goal": "When two things change, fill a table.",
    "steps": [
        read("The big idea",
             "When a subproblem depends on **two** values, such as a row and column, or positions in two strings, "
             "the state is `dp[i][j]`. Fill the table so every cell's dependencies are filled first.\n\n"
             "Create it safely:",
             code="dp = [[0] * cols for _ in range(rows)]   # correct\ndp = [[0] * cols] * rows                 # BUG: rows share one list"),
        trace("Paths from top-left to bottom-right, moving right/down", [
            F("grid", [[1, 1, 1], [1, "", ""], [1, "", ""]], "Top row and left column: only 1 way each.",
              hi=[[0, 0], [0, 1], [0, 2], [1, 0], [2, 0]]),
            F("grid", [[1, 1, 1], [1, 2, ""], [1, "", ""]], "dp[1][1] = from above + from the left = 1 + 1 = 2.", hi=[[1, 1]]),
            F("grid", [[1, 1, 1], [1, 2, 3], [1, 3, ""]], "dp[1][2] = 1 + 2 = 3, dp[2][1] = 2 + 1 = 3.", hi=[[1, 2], [2, 1]]),
            F("grid", [[1, 1, 1], [1, 2, 3], [1, 3, 6]], "dp[2][2] = 3 + 3 = 6 paths. Each cell once: O(rows × cols).", hi=[[2, 2]]),
        ], intro="Each cell adds up the cells it can be reached from."),
        choice("What's wrong with `dp = [[0] * 3] * 2`?", ["Both rows are the SAME list, so editing one edits both",
                                                           "It makes a 3×2 table", "Nothing"], 0,
               "`* 2` copies the reference, not the row. Use a list comprehension."),
        choice("Longest common subsequence of 'abc' and 'ac' has length:", ["2", "1", "3", "0"], 0,
               "'ac' appears in both, in order (letters needn't be next to each other)."),
        choice("LCS: text1[i-1] == text2[j-1]. Fill the blank:", ["1 + dp[i-1][j-1]", "dp[i-1][j] + dp[i][j-1]",
                                                                 "max(dp[i-1][j], dp[i][j-1])", "0"], 0,
               "A matching letter extends the best answer for both strings without it.",
               code="if text1[i-1] == text2[j-1]:\n    dp[i][j] = ___"),
        teach("How do you know a DP problem needs a 2-D table?",
              "When the state depends on two changing values, like a grid position or an index into each of two "
              "strings. dp[i][j] is built from neighbouring cells that are already filled."),
    ],
}

# ---------------------------------------------------------------- bits
LESSONS["bits"] = {
    "title": "Training: Bit Manipulation",
    "goal": "Use XOR, AND and shifts as tiny superpowers.",
    "steps": [
        read("The big idea",
             "Numbers are bits. A few operators solve whole problems:\n\n"
             "- `a ^ b` (XOR): `x ^ x == 0` and `x ^ 0 == x`, so pairs cancel out\n"
             "- `n & 1`: is the last bit 1 (odd)?\n- `n & (n - 1)`: removes the lowest 1 bit\n"
             "- `n >> 1`: shift right (divide by 2)\n\n"
             "Python ints never overflow, so 32-bit problems need a mask: `& 0xFFFFFFFF`."),
        trace("XOR everything in [7, 3, 7]", [
            F("array", [7, 3, 7], "x = 0 ^ 7 = 7 (0b111).", hi=[0], mem=M("x", ["0b111"])),
            F("array", [7, 3, 7], "x = 7 ^ 3 = 4 (0b111 ^ 0b011 = 0b100).", hi=[1], mem=M("x", ["0b100"])),
            F("array", [7, 3, 7], "x = 4 ^ 7 = 3 (0b100 ^ 0b111 = 0b011). The two 7s cancelled out: the odd one is 3.",
              hi=[2], mem=M("x", ["0b011 = 3"])),
        ], intro="Equal numbers cancel under XOR."),
        choice("What does this print?", ["6", "8", "2", "1"], 0, "101 ^ 011 = 110, which is 6.", code="print(5 ^ 3)"),
        choice("For n > 0, `n & (n - 1) == 0` means:", ["n is a power of two", "n is odd", "n is zero", "n is prime"], 0,
               "A power of two has a single 1 bit; removing it leaves 0."),
        choice("What does this print?", ["2", "3", "1", "10"], 0, "10 is 0b1010: two 1 bits.", code='print(bin(10).count("1"))'),
        teach("Why does XOR-ing every number find the one without a pair?",
              "XOR of a number with itself is 0 and XOR with 0 changes nothing, and order doesn't matter. All pairs "
              "cancel and only the unpaired number is left."),
    ],
}

# ---------------------------------------------------------------- math & geometry
LESSONS["math"] = {
    "title": "Training: Math & Geometry",
    "goal": "Learn the matrix and number tricks that keep showing up.",
    "steps": [
        read("The big idea",
             "A few reusable tricks:\n\n"
             "- **Rotate a matrix 90° clockwise** = transpose, then reverse each row\n"
             "- **Spiral order**: shrink four boundaries (top, bottom, left, right)\n"
             "- **Digits**: `n % 10` is the last digit, `n // 10` drops it\n"
             "- **Fast power**: x^n = (x^(n/2))², so O(log n)",
             code="rows = list(zip(*matrix))   # transpose with zip"),
        trace("Rotate 90 degrees clockwise", [
            F("grid", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "Start."),
            F("grid", [[1, 4, 7], [2, 5, 8], [3, 6, 9]], "Transpose: rows become columns (swap [i][j] with [j][i]).",
              hi=[[0, 1], [1, 0], [0, 2], [2, 0], [1, 2], [2, 1]]),
            F("grid", [[7, 4, 1], [8, 5, 2], [9, 6, 3]], "Reverse each row. Rotated in place, O(n^2) for an n×n matrix.",
              hi=[[0, 0], [1, 0], [2, 0]]),
        ], intro="Two simple moves make a rotation."),
        choice("What does this print?", ["[(1, 3), (2, 4)]", "[(1, 2), (3, 4)]", "[1, 2, 3, 4]"], 0,
               "zip(*rows) pairs up the columns: the transpose.", code="print(list(zip(*[[1, 2], [3, 4]])))"),
        choice("To read the digits of n one at a time:", ["n % 10, then n //= 10", "str(n)[0], then n -= 1", "n / 10"], 0,
               "% 10 gives the last digit and // 10 removes it. Repeat until n is 0."),
        choice("Computing x^n by halving n each step is:", ["O(log n)", "O(n)", "O(n^2)", "O(1)"], 0,
               "x^n = (x^(n//2))^2, so n halves every step."),
        teach("How do you rotate an n×n matrix 90° clockwise in place?",
              "Transpose it (swap matrix[i][j] with matrix[j][i]), then reverse each row."),
    ],
}


def quiz_count(lesson_id: str) -> int:
    return sum(1 for s in LESSONS[lesson_id]["steps"] if s["type"] == "choice")


# =====================================================================================================
# Advanced technique lessons. Each unlocks right before the first quest in its region that needs it
# ("before"), so every quest, Easy through Hard, is preceded by a lesson that teaches its technique.
# =====================================================================================================

LESSONS["arrays_2"] = {
    "title": "Arrays: Buckets, Prefixes & Encoding",
    "goal": "Learn the tricks behind the harder Arrays & Hashing quests.",
    "before": 347,
    "steps": [
        read("Your new toolbox",
             "- **Bucket sort by count**: a count is never bigger than n, so put items in `buckets[count]`. Top-k in O(n).\n"
             "- **Prefix / suffix passes**: the product of everything except `nums[i]` = (everything left) × (everything right). Two passes, no division.\n"
             "- **Encode strings** as `length + '#' + word`, so any character, even '#', can appear in a word.\n"
             "- **Sudoku boxes**: `(r // 3, c // 3)` names the 3×3 box a cell belongs to.\n"
             "- **Sequence starts**: `x` starts a run only if `x - 1` is not in the set.",
             code="out, prefix = [1] * n, 1\nfor i in range(n):          # left pass\n    out[i] = prefix\n    prefix *= nums[i]"),
        trace("Product of everything except self, [1, 2, 3, 4]", [
            F("array", [1, 2, 3, 4], "Left pass: out[i] = product of everything LEFT of i.", mem=M("out", ["[1, 1, 2, 6]"])),
            F("array", [1, 2, 3, 4], "Right pass from the end, carrying suffix = 1. i = 3: out[3] = 6 × 1 = 6, suffix = 4.", hi=[3],
              mem=M("out / suffix", ["[1, 1, 2, 6]", "4"])),
            F("array", [1, 2, 3, 4], "i = 2: out[2] = 2 × 4 = 8, suffix = 12.", hi=[2], mem=M("out / suffix", ["[1, 1, 8, 6]", "12"])),
            F("array", [1, 2, 3, 4], "i = 1: 1 × 12 = 12, then i = 0: 1 × 24 = 24. Answer [24, 12, 8, 6]: O(n), no division.",
              hi=[0, 1], mem=M("out", ["[24, 12, 8, 6]"])),
        ], intro="Two passes give every 'all except me' product."),
        choice("What does this print?", ["[5] [7]", "[7] [5]", "[9] [5]", "[5, 7] []"], 0,
               "5 appears 3 times and 7 twice, so they land in buckets 3 and 2.",
               code="from collections import Counter\ncnt = Counter([5, 5, 7, 5, 7, 9])\nbuckets = [[] for _ in range(7)]\n"
                    "for x, f in cnt.items():\n    buckets[f].append(x)\nprint(buckets[3], buckets[2])"),
        choice("What does this print?", ["(1, 2)", "(4, 7)", "(1, 1)", "(2, 1)"], 0,
               "Row 4 is in box-row 1 and column 7 in box-column 2.", code="r, c = 4, 7\nprint((r // 3, c // 3))"),
        choice("Why encode words as '3#abc' instead of joining them with commas?",
               ["A word could contain a comma, but the length tells you exactly where it ends", "Commas are slower",
                "Python can't split on commas"], 0,
               "Reading the length first means the contents never confuse the decoder."),
        choice("In a set of numbers, when is x the START of a consecutive run?", ["When x - 1 is not in the set",
                                                                                "When x + 1 is in the set", "When x is the smallest"], 0,
               "Only starts begin counting upward, so each run is walked once: O(n) overall."),
        teach("How do you get the product of everything except nums[i] without division?",
              "Make one pass from the left storing the product of everything before i, then one pass from the right "
              "multiplying in the product of everything after i."),
    ],
}

LESSONS["two_pointers_2"] = {
    "title": "Two Pointers: 3Sum, Walls & Water",
    "goal": "Fix one value, skip duplicates, and move the side that limits you.",
    "before": 15,
    "steps": [
        read("Your new toolbox",
             "- **k-Sum**: sort, fix one number with a loop, then two-pointer the rest: O(n^2) for 3Sum.\n"
             "- **Skip duplicates** after sorting: `if i > 0 and nums[i] == nums[i - 1]: continue`.\n"
             "- **Container**: area = width × the SHORTER wall. Always move the shorter wall; moving the taller one can't help.\n"
             "- **Trapped water** at i = `min(max_left, max_right) - height[i]`. With two pointers, move the side whose max is smaller."),
        trace("Biggest container in [1, 8, 6, 2, 5, 4, 8, 3, 7]", [
            F("array", [1, 8, 6, 2, 5, 4, 8, 3, 7], "min(1, 7) × 8 = 8. The left wall (1) limits us: move it.", hi=[0, 8],
              ptr={"l": 0, "r": 8}, mem=M("best", ["8"])),
            F("array", [1, 8, 6, 2, 5, 4, 8, 3, 7], "min(8, 7) × 7 = 49. New best. Now the right wall is shorter: move r.", hi=[1, 8],
              ptr={"l": 1, "r": 8}, mem=M("best", ["49"])),
            F("array", [1, 8, 6, 2, 5, 4, 8, 3, 7], "min(8, 3) × 6 = 18. Move r again.", hi=[1, 7], ptr={"l": 1, "r": 7},
              mem=M("best", ["49"])),
            F("array", [1, 8, 6, 2, 5, 4, 8, 3, 7], "...and so on until they meet. One pass, O(n). Best stays 49.", hi=[1, 6],
              ptr={"l": 1, "r": 6}, mem=M("best", ["49"])),
        ], intro="Width only shrinks, so the only hope is a taller short wall."),
        choice("Left wall is 3, right wall is 9. Which pointer moves?", ["l (the shorter wall)", "r (the taller wall)", "Both"], 0,
               "The area is capped by the 3. Moving the 9 inward can only shrink the area."),
        choice("What does this print?", ["7", "6", "9", "4"], 0,
               "Water per index = min(left max, right max) - height: 0 + 3 + 1 + 3 + 0 = 7.",
               code="h = [3, 0, 2, 0, 4]\nleft = [max(h[:i + 1]) for i in range(len(h))]\nright = [max(h[i:]) for i in range(len(h))]\n"
                    "print(sum(min(l, r) - x for l, r, x in zip(left, right, h)))"),
        choice("After sorting [-1, -1, 0, 1, 2], why skip i when nums[i] == nums[i - 1]?",
               ["Otherwise the same triplet is found twice", "It's faster but not needed", "Negative numbers must be skipped"], 0,
               "Starting from an equal value repeats the same search, so you'd get duplicate answers."),
        choice("3Sum with sorting plus two pointers costs:", ["O(n^2)", "O(n^3)", "O(n log n)", "O(n)"], 0,
               "Sorting is O(n log n), then an O(n) two-pointer scan for each of n fixed values."),
        teach("Explain the 3Sum strategy in your own words.",
              "Sort the array, fix one number at a time, and use two pointers on the rest to find pairs that cancel it "
              "out. Skip equal neighbours so no triplet repeats."),
    ],
}

LESSONS["stack_2"] = {
    "title": "Stack: Min Stacks, RPN & Monotonic Stacks",
    "goal": "Store extra state on the stack and keep it sorted to answer 'next bigger' fast.",
    "before": 155,
    "steps": [
        read("Your new toolbox",
             "- **Min stack**: push `(value, min_so_far)` pairs so the minimum is always on top, O(1).\n"
             "- **Reverse Polish notation**: numbers go on the stack; an operator pops `b` then `a` and pushes `a op b`. "
             "LeetCode division truncates toward zero: `int(a / b)`.\n"
             "- **Generate parentheses**: backtrack with counts: add '(' while open < n, ')' while close < open.\n"
             "- **Monotonic stack**: keep indexes whose values decrease; a bigger value pops and answers them. "
             "For a histogram, keep heights increasing; a popped bar's width runs to the current index."),
        trace("Next greater element for [2, 1, 5, 3]", [
            F("array", [2, 1, 5, 3], "2: nothing to compare. Push index 0.", hi=[0], mem=M("stack / answer", ["[2]", "[?, ?, ?, ?]"])),
            F("array", [2, 1, 5, 3], "1 is smaller than the top (2): push it. The stack stays decreasing.", hi=[1],
              mem=M("stack / answer", ["[2, 1]", "[?, ?, ?, ?]"])),
            F("array", [2, 1, 5, 3], "5 is bigger: pop 1 (answer 5), pop 2 (answer 5). Push 5.", hi=[2],
              mem=M("stack / answer", ["[5]", "[5, 5, ?, ?]"])),
            F("array", [2, 1, 5, 3], "3 < 5: push. Anything left never found a bigger value: -1. Each index pushed and popped once: O(n).",
              hi=[3], mem=M("stack / answer", ["[5, 3]", "[5, 5, -1, -1]"])),
        ], intro="Waiting items sit on the stack until something bigger arrives."),
        choice("What does this print?", ["6", "4", "2", "9"], 0,
               "13 / 5 = 2.6, truncated to 2; then 4 + 2 = 6.",
               code='st = []\nfor t in ["4", "13", "5", "/", "+"]:\n    if t in "+-*/":\n        b, a = st.pop(), st.pop()\n'
                    '        st.append(a + b if t == "+" else a - b if t == "-" else a * b if t == "*" else int(a / b))\n'
                    "    else:\n        st.append(int(t))\nprint(st[0])"),
        choice("What does this print?", ["-3 -4", "-4 -4", "-3 -3", "-4 -3"], 0,
               "int(-7 / 2) truncates toward zero (-3), but // floors (-4). RPN wants truncation.",
               code="print(int(-7 / 2), -7 // 2)"),
        choice("How does a min stack return the minimum in O(1)?",
               ["Each entry stores the minimum so far along with its value", "It sorts on every push", "It scans the stack"], 0,
               "When you pop, the previous minimum is right there in the entry below."),
        choice("A monotonic stack over n items costs:", ["O(n): each index is pushed and popped at most once", "O(n^2)",
                                                         "O(n log n)"], 0,
               "The inner while loop pops, and there are only n pushes to pop."),
        teach("When would you use a monotonic stack?",
              "When each item needs the next (or previous) bigger or smaller item. Keep a stack in sorted order; a new "
              "item pops and answers everything it beats, so the whole thing is O(n)."),
    ],
}

LESSONS["sliding_window_2"] = {
    "title": "Sliding Window: Variable Windows & Deques",
    "goal": "Grow and shrink windows with counters; track window maximums with a deque.",
    "before": 3,
    "steps": [
        read("Your new toolbox",
             "- **Variable window**: move r to grow; `while` the window is invalid, move l to shrink. Keep counts in a dict.\n"
             "- **At most k replacements**: the window is valid while `length - most_common_count <= k`.\n"
             "- **Anagram inside a string**: a fixed window of len(p); compare counts.\n"
             "- **Minimum window**: count how many required letters are satisfied (`have == need`), shrink while it's valid.\n"
             "- **Window maximum**: a `deque` of indexes with decreasing values; the front is the max."),
        trace("Longest piece of \"eceba\" with at most 2 different letters", [
            F("array", list("eceba"), "Grow: 'e'.", hi=[0], ptr={"l": 0, "r": 0}, mem=M("counts / best", ["e:1", "1"])),
            F("array", list("eceba"), "Grow: 'c', then 'e'. Two kinds, still valid. Length 3.", hi=[0, 1, 2], ptr={"l": 0, "r": 2},
              mem=M("counts / best", ["e:2 c:1", "3"])),
            F("array", list("eceba"), "'b' makes 3 kinds. Shrink from l until only 2 remain: drop 'e', then 'c'.", hi=[2, 3],
              ptr={"l": 2, "r": 3}, mem=M("counts / best", ["e:1 b:1", "3"])),
            F("array", list("eceba"), "'a' breaks it again; shrink past 'e'. Best stays 3 ('ece'). O(n).", hi=[3, 4],
              ptr={"l": 3, "r": 4}, mem=M("counts / best", ["b:1 a:1", "3"])),
        ], intro="Grow on the right, shrink on the left only when the rule breaks."),
        choice("What does this print?", ["True", "False"], 0, "Same letters with the same counts, so the Counters are equal.",
               code='from collections import Counter\nprint(Counter("ab") == Counter("ba"))'),
        choice("What does this print?", ["[0, 1, 2]", "[1, 2, 3]", "[0, 1, 2, 3]", "[2, 3]"], 0,
               "appendleft adds 0 at the front, pop removes 3 from the back.",
               code="from collections import deque\nq = deque([1, 2, 3])\nq.appendleft(0)\nq.pop()\nprint(list(q))"),
        choice("Fill the blank: the window is valid with at most k replacements while", ["(r - l + 1) - max_count", "r - l", "max_count - k", "len(count)"], 0,
               "Everything that isn't the most common letter must be replaced.",
               code="while ___ > k:\n    count[s[l]] -= 1\n    l += 1"),
        choice("Why a deque for the sliding window maximum?",
               ["It keeps candidates in decreasing order, so the max is at the front and each index enters and leaves once",
                "Deques sort automatically", "It's the only way to get O(1) memory"], 0,
               "Smaller values behind a bigger one can never be the max, so pop them from the back."),
        teach("Describe the variable-size window recipe.",
              "Expand r and update counts; while the window breaks the rule, remove s[l] from the counts and move l. "
              "Record the best valid window after each step."),
    ],
}

LESSONS["binary_search_2"] = {
    "title": "Binary Search: Answers, Rotations & Grids",
    "goal": "Binary search things that aren't plain sorted lists.",
    "before": 74,
    "steps": [
        read("Your new toolbox",
             "- **Sorted matrix as one list**: index i maps to `(i // cols, i % cols)`.\n"
             "- **Search the answer**: binary search a range of possible answers with a yes/no `works(mid)` check.\n"
             "- **Rotated sorted array**: one half is always sorted; check whether the target sits in that half.\n"
             "- **Time-based lookups**: timestamps arrive in order, so `bisect_right` finds the latest one ≤ t.\n"
             "- **Median of two sorted arrays**: binary search where to cut the smaller array.",
             code="lo, hi = 1, max(piles)\nwhile lo < hi:\n    mid = (lo + hi) // 2\n    if works(mid):\n        hi = mid       # works: try smaller\n"
                  "    else:\n        lo = mid + 1   # too slow: go bigger\nreturn lo"),
        trace("Minimum of rotated [4, 5, 6, 7, 0, 1, 2]", [
            F("array", [4, 5, 6, 7, 0, 1, 2], "mid = 7 > nums[r] = 2: the drop is to the right. l = mid + 1.", hi=[3],
              ptr={"l": 0, "m": 3, "r": 6}),
            F("array", [4, 5, 6, 7, 0, 1, 2], "mid = 1 ≤ 2: the right part is sorted, the min is at mid or left. r = mid.", hi=[5],
              ptr={"l": 4, "m": 5, "r": 6}),
            F("array", [4, 5, 6, 7, 0, 1, 2], "mid = 0 ≤ 1: r = mid. Now l == r: the minimum is 0. O(log n).", hi=[4],
              ptr={"l": 4, "m": 4, "r": 4}),
        ], intro="Compare mid with the right end to find which side holds the drop."),
        choice("What does this print?", ["2 1", "1 2", "2 2", "3 1"], 0, "9 // 4 = 2 (row), 9 % 4 = 1 (column).",
               code="cols, i = 4, 9\nprint(i // cols, i % cols)"),
        choice("What does this print?", ["8", "7", "6", "9"], 0,
               "Hours at speed 4: ceil(3/4)=1, ceil(6/4)=2, ceil(7/4)=2, ceil(11/4)=3. Total 8.",
               code="import math\npiles, k = [3, 6, 7, 11], 4\nprint(sum(math.ceil(p / k) for p in piles))"),
        choice("What does this print?", ["4", "9", "1", "5"], 0,
               "bisect_right(times, 5) = 2, so times[1] = 4 is the latest time ≤ 5.",
               code="import bisect\ntimes = [1, 4, 9]\ni = bisect.bisect_right(times, 5)\nprint(times[i - 1])"),
        choice("Searching the answer works when:", ["If an answer works, every bigger (or smaller) answer also works",
                                                    "The input is sorted", "The answer is an index"], 0,
               "That one-way yes/no flip is what lets you throw half the range away."),
        teach("How do you binary search on the answer?",
              "Pick the range of possible answers, check the middle with a yes/no test, and keep the half where the "
              "best answer must be. It needs the test to flip from no to yes only once."),
    ],
}

LESSONS["linked_list_2"] = {
    "title": "Linked List: Combos, Gaps & LRU",
    "goal": "Combine pointer tricks and pair lists with hash maps and heaps.",
    "before": 143,
    "steps": [
        read("Your new toolbox",
             "- **Reorder**: find the middle (fast/slow), reverse the second half, merge the halves alternately.\n"
             "- **Nth from the end**: move fast n steps ahead, then move both; slow stops just before the target.\n"
             "- **Copy with random pointers**: a dict from old node to new node, two passes.\n"
             "- **Add two numbers**: walk both lists, `digit = total % 10`, `carry = total // 10`.\n"
             "- **Find the duplicate**: treat each value as a next pointer, then Floyd's cycle start.\n"
             "- **LRU cache**: a dict plus a doubly linked list, or `OrderedDict` with `move_to_end` / `popitem(last=False)`.\n"
             "- **Merge k lists**: a heap of `(val, i, node)`.\n- **Reverse in groups of k**: reverse k nodes, reconnect, repeat."),
        trace("Remove the 2nd node from the end of 1 to 5", [
            F("list", [1, 2, 3, 4, 5], "Both pointers start at the head.", ptr={"slow": 0, "fast": 0}),
            F("list", [1, 2, 3, 4, 5], "Move fast 2 steps ahead to open a gap of n.", hi=[2], ptr={"slow": 0, "fast": 2}),
            F("list", [1, 2, 3, 4, 5], "Move both until fast is on the last node. slow.next (4) is 2nd from the end.", hi=[3],
              ptr={"slow": 2, "fast": 4}),
            F("list", [1, 2, 3, 5], "slow.next = slow.next.next skips it. One pass.", hi=[2], ptr={"slow": 2}),
        ], intro="A fixed gap between two pointers measures distance from the end."),
        choice("What does this print?", ["6 1", "16 0", "1 6", "6 0"], 0, "7 + 8 + carry 1 = 16: write 6, carry 1.",
               code="total = 7 + 8 + 1\nprint(total % 10, total // 10)"),
        choice("What does this print?", ["['c', 'a']", "['a', 'b']", "['b', 'c']", "['a', 'c']"], 0,
               "Order after move_to_end: b, c, a. popitem(last=False) evicts the oldest: b.",
               code='from collections import OrderedDict\nd = OrderedDict()\nd["a"] = 1\nd["b"] = 2\nd["c"] = 3\n'
                    'd.move_to_end("a")\nd.popitem(last=False)\nprint(list(d))'),
        choice("For a heap of list nodes, why push (node.val, i, node) instead of (node.val, node)?",
               ["If two values tie, Python would compare nodes and crash; i breaks ties", "It's faster", "i is the answer"], 0,
               "Tuples compare item by item. ListNode has no <, so a tie needs a unique tiebreaker."),
        choice("To reorder 1→2→3→4→5 into 1→5→2→4→3 in place:",
               ["Find the middle, reverse the second half, merge alternately", "Sort the values",
                "Copy into a list and rebuild a new list"], 0,
               "Three basic moves you already know, chained together, with O(1) extra space."),
        teach("How does an LRU cache get O(1) get and put?",
              "A dict finds a node instantly, and a doubly linked list keeps usage order: move a used key to the front "
              "and evict from the back when full."),
    ],
}

LESSONS["trees_2"] = {
    "title": "Trees: Heights, Levels & BST Bounds",
    "goal": "Return one thing while tracking another, walk level by level, and respect BST bounds.",
    "before": 543,
    "steps": [
        read("Your new toolbox",
             "- **Return height, track the best**: diameter through a node = left height + right height; keep the max in a variable.\n"
             "- **Balanced check**: return the height, or -1 as soon as a subtree is unbalanced.\n"
             "- **Same tree / subtree**: compare roots, then recurse into both pairs of children.\n"
             "- **Level by level**: `for _ in range(len(q))` processes exactly one level. Right-side view = last of each level.\n"
             "- **Pass info down**: count good nodes by carrying the max seen so far.\n"
             "- **Validate a BST** with `(low, high)` bounds from all ancestors, not just the parent.\n"
             "- **BST walks**: in-order visits sorted (k-th smallest); for the LCA, go down until p and q split.",
             code="best = 0\ndef height(node):\n    global best\n    if not node:\n        return 0\n    l, r = height(node.left), height(node.right)\n"
                  "    best = max(best, l + r)      # diameter through this node\n    return 1 + max(l, r)"),
        trace("Level order of [3, 9, 20, -, -, 15, 7]", [
            F("tree", [3, 9, 20, None, None, 15, 7], "Level 0: the queue holds just 3.", hi=[0], mem=M("levels", ["[3]"])),
            F("tree", [3, 9, 20, None, None, 15, 7], "Pop len(q) = 1 node, push its children. Level 1: 9, 20.", hi=[1, 2],
              mem=M("levels", ["[3]", "[9, 20]"])),
            F("tree", [3, 9, 20, None, None, 15, 7], "Level 2: 15, 7. Right-side view = last of each level: 3, 20, 7.",
              hi=[5, 6], mem=M("levels", ["[3]", "[9, 20]", "[15, 7]"])),
        ], intro="Count the queue's size before each level so levels never mix."),
        choice("What does this print?", ["[[1], [2, 3], [4]]", "[[1, 2, 3, 4]]", "[[1], [2], [3], [4]]", "[[4], [2, 3], [1]]"], 0,
               "Each pass of the for-loop handles exactly the nodes that were in the queue at its start: one level.",
               code="from collections import deque\ntree = {1: [2, 3], 2: [4], 3: [], 4: []}\nq, levels = deque([1]), []\nwhile q:\n"
                    "    level = []\n    for _ in range(len(q)):\n        node = q.popleft()\n        level.append(node)\n        q.extend(tree[node])\n"
                    "    levels.append(level)\nprint(levels)"),
        choice("Root 5 has a left child 3, and 3 has a right child 6. Is it a valid BST?",
               ["No: 6 is in 5's left subtree, so it must be less than 5", "Yes: 6 > 3", "Yes: every parent has at most 2 children"], 0,
               "Checking only the parent misses this. Pass (low, high) bounds down from every ancestor."),
        choice("The diameter through a node equals:", ["height(left) + height(right)", "height(left) * height(right)",
                                                      "1 + max(height(left), height(right))"], 0,
               "The longest path through it goes down the deepest branch on each side. 1 + max(...) is the height you return."),
        choice("BST with root 6. Lowest common ancestor of 2 and 8?", ["6", "2", "8", "4"], 0,
               "2 < 6 < 8: they split at 6, so 6 is the lowest node that has both below it."),
        teach("How do you validate a BST?",
              "Recurse with a (low, high) range: every node must be strictly inside it, the left child gets (low, "
              "node.val) and the right child gets (node.val, high)."),
    ],
}

LESSONS["trees_3"] = {
    "title": "Trees: Build, Serialize & Max Path",
    "goal": "Rebuild trees from traversals, turn them into strings, and find the best path.",
    "before": 105,
    "steps": [
        read("Your new toolbox",
             "- **Build from preorder + inorder**: preorder[0] is the root; its position in inorder splits left from right. "
             "A dict `value -> inorder index` makes it O(n).\n"
             "- **Max path sum**: each node returns its best downward gain `val + max(0, best child gain)`; a global tracks "
             "`val + left gain + right gain`.\n"
             "- **Serialize**: preorder with `N` for empty children; deserialize by reading values in the same order with an iterator."),
        trace("Build from preorder [3, 9, 20, 15, 7] and inorder [9, 3, 15, 20, 7]", [
            F("tree", [3], "preorder[0] = 3 is the root. In inorder, 9 is left of 3; 15, 20, 7 are right of it.", hi=[0]),
            F("tree", [3, 9], "Next in preorder: 9. Its inorder slice is just [9]: a leaf on the left.", hi=[1]),
            F("tree", [3, 9, 20], "Next: 20, root of the right part [15, 20, 7].", hi=[2]),
            F("tree", [3, 9, 20, None, None, 15, 7], "15 is left of 20 in inorder, 7 is right. Done: every value placed once.",
              hi=[5, 6]),
        ], intro="Preorder says WHO is the root; inorder says WHAT goes left and right."),
        choice("What does this print?", ["1,2,N,N,N", "1,2,N", "2,1,N,N,N", "1,N,2,N,N"], 0,
               "Preorder: 1, then 2's subtree (2, N, N), then 1's empty right (N).",
               code='def ser(node):\n    if node is None:\n        return ["N"]\n    val, left, right = node\n'
                    '    return [str(val)] + ser(left) + ser(right)\n\nprint(",".join(ser((1, (2, None, None), None))))'),
        choice("A child's best downward gain is -4. What does the parent use for that side?", ["0", "-4", "4", "Its own value"], 0,
               "A negative branch only hurts, so take max(0, gain) and leave it out."),
        choice("preorder [1, 2, 3], inorder [2, 1, 3]. The root and its children are:",
               ["Root 1, left 2, right 3", "Root 2, left 1, right 3", "Root 3, left 2, right 1"], 0,
               "preorder[0] = 1; in inorder, 2 is on its left and 3 on its right."),
        teach("How does max path sum work at each node?",
              "Each node returns its value plus the better of its children's gains (ignoring negatives) to its parent, "
              "while updating a global best with value + left gain + right gain, a path that bends at this node."),
    ],
}

LESSONS["tries_2"] = {
    "title": "Tries: Wildcards & Grid Search",
    "goal": "Search tries with wildcards and combine a trie with grid backtracking.",
    "before": 211,
    "steps": [
        read("Your new toolbox",
             "- **Wildcard '.'**: at a dot, try EVERY child (DFS); normal letters follow one path.\n"
             "- **Many words on a grid**: put all the words in a trie, then DFS the board ONCE. Stop as soon as the path "
             "isn't a prefix of any word. Store the word at its end node and remove it once found."),
        trace('Search ".at" in a trie of bat, cat, car', [
            F("array", list(".at"), "'.' matches anything: branch into BOTH 'b' and 'c'.", hi=[0], mem=M("paths", ["b", "c"])),
            F("array", list(".at"), "'a': both b→a and c→a exist.", hi=[1], mem=M("paths", ["b→a", "c→a"])),
            F("array", list(".at"), "'t': b→a→t is the end of 'bat'. Found! (c→a→t would also work.)", hi=[2],
              mem=M("paths", ["b→a→t ✔", "c→a→t ✔"])),
        ], intro="A dot fans out; letters keep to one path."),
        choice("What does this print?", ["['e', 'o']", "['o', 'e']", "['t']", "['$']"], 0,
               "Both words go through 't'; under it the children are 'o' (to) and 'e' (tea).",
               code='root = {}\nfor w in ["to", "tea"]:\n    node = root\n    for ch in w:\n        node = node.setdefault(ch, {})\n'
                    '    node["$"] = True\nprint(sorted(root["t"].keys()))'),
        choice("At a '.' in the search word, the search must:", ["Try every child of the current node", "Skip the dot",
                                                               "Stop and return False"], 0,
               "The dot can be any letter, so any child could lead to a match."),
        choice("Word Search II: why build a trie of the WORDS instead of searching the board once per word?",
               ["One DFS checks all words at once and stops early on dead prefixes", "Tries use less memory than lists",
                "Grids can't be searched for single words"], 0,
               "With thousands of words, per-word searches repeat the same board walks over and over."),
        teach("How do you search a grid for many words at once?",
              "Insert the words into a trie, then backtrack from every cell while the current path is still in the "
              "trie. Record words when you hit an end node, and prune paths that aren't prefixes."),
    ],
}

LESSONS["heap_2"] = {
    "title": "Heap: K-th Items, Scheduling & Two Heaps",
    "goal": "Keep the right k items, schedule by frequency, and track a running median.",
    "before": 973,
    "steps": [
        read("Your new toolbox",
             "- **k smallest / closest**: `heapq.nsmallest(k, items, key=...)`, or a max-heap of size k. Compare "
             "`x*x + y*y`, no square root needed.\n"
             "- **k-th largest**: a min-heap of size k; its top is the answer.\n"
             "- **Task scheduler**: always run the most frequent remaining tasks first (max-heap of counts plus a cooldown queue).\n"
             "- **Merge many sorted feeds**: a heap holding each feed's newest item.\n"
             "- **Running median**: a max-heap for the lower half (negated) and a min-heap for the upper half, sizes within 1."),
        trace("Running median of 5, 15, 1, 3", [
            F("array", [5, 15, 1, 3], "Add 5 to the lower half. Median 5.", hi=[0], mem=M("low / high", ["[5]", "[]"])),
            F("array", [5, 15, 1, 3], "Add 15: it's bigger than the low max, so it goes high. Median (5 + 15) / 2 = 10.", hi=[1],
              mem=M("low / high", ["[5]", "[15]"])),
            F("array", [5, 15, 1, 3], "Add 1 to low. Low has one extra: median 5.", hi=[2], mem=M("low / high", ["[5, 1]", "[15]"])),
            F("array", [5, 15, 1, 3], "Add 3 to low, then move low's max (5) up to rebalance. Median (3 + 5) / 2 = 4.", hi=[3],
              mem=M("low / high", ["[3, 1]", "[5, 15]"])),
        ], intro="The middle values sit on top of the two heaps."),
        choice("What does this print?", ["[(1, 'b'), (3, 'c')]", "[(5, 'a'), (3, 'c')]", "[(1, 'b')]", "[1, 3]"], 0,
               "nsmallest returns the 2 smallest tuples in order.",
               code="import heapq\nprint(heapq.nsmallest(2, [(5, 'a'), (1, 'b'), (3, 'c')]))"),
        choice("What does this print?", ["4", "7", "3", "1"], 0,
               "The heap keeps only the 2 largest seen so far ([4, 7]), so its top is the 2nd largest: 4.",
               code="import heapq\nh = []\nfor x in [4, 1, 7, 3]:\n    heapq.heappush(h, x)\n    if len(h) > 2:\n        heapq.heappop(h)\nprint(h[0])"),
        choice("Why two heaps for a running median?",
               ["The max of the lower half and the min of the upper half are the middle values, read in O(1)",
                "One heap can't hold duplicates", "It sorts the stream"], 0,
               "Each insert is O(log n), and the median is always on top."),
        teach("How do you find the k-th largest element with a heap?",
              "Keep a min-heap of size k: push each number and pop when it has more than k. The smallest of the k "
              "largest, the heap's top, is the k-th largest. O(n log k)."),
    ],
}

LESSONS["backtracking_2"] = {
    "title": "Backtracking: Reuse, Duplicates & Pruning",
    "goal": "Handle reuse, duplicate inputs, permutations, grids and constraints like N-Queens.",
    "before": 39,
    "steps": [
        read("Your new toolbox",
             "- **Reuse allowed** (combination sum): recurse with `i`, not `i + 1`.\n"
             "- **Duplicate inputs**: sort, then `if i > start and nums[i] == nums[i - 1]: continue`.\n"
             "- **Permutations**: track which items are used (a set or list of booleans).\n"
             "- **Grid search**: mark the cell, try 4 neighbours, unmark it.\n"
             "- **Partitioning** (palindromes) and **phone letters**: choose the next piece, recurse on the rest.\n"
             "- **N-Queens**: sets of used columns, `r - c` diagonals and `r + c` anti-diagonals.\n"
             "- **Prune early**: stop as soon as the remaining target drops below 0."),
        trace("Combination sum of [2, 3] to reach 5", [
            F("array", [2, 3], "Take 2 (remaining 3). Reuse is allowed, so stay on 2.", hi=[0], mem=M("path / found", ["[2]", "—"])),
            F("array", [2, 3], "Take 2 again: remaining 1. Another 2 would go below 0: prune.", hi=[0], mem=M("path / found", ["[2, 2]", "—"])),
            F("array", [2, 3], "Pop 2, try 3: [2, 3] hits exactly 5. Save it.", hi=[1], mem=M("path / found", ["[2, 3]", "[2, 3]"])),
            F("array", [2, 3], "Start at 3: [3, 3] overshoots. Never go back to 2, so [3, 2] can't repeat [2, 3].", hi=[1],
              mem=M("path / found", ["[3]", "[2, 3]"])),
        ], intro="Only move forward through the list, so each combination appears once."),
        choice("What does this print?", ["6", "3", "9", "27"], 0, "3 items can be ordered 3! = 3 × 2 × 1 = 6 ways.",
               code="from itertools import permutations\nprint(len(list(permutations([1, 2, 3]))))"),
        choice("What does this print?", ["6", "8", "5", "4"], 0,
               "Subsets of [1, 2, 2] without repeats: [], [1], [1,2], [1,2,2], [2], [2,2]. The skip removes duplicates.",
               code="nums = sorted([2, 1, 2])\nres = []\ndef go(start, path):\n    res.append(path[:])\n    for i in range(start, len(nums)):\n"
                    "        if i > start and nums[i] == nums[i - 1]:\n            continue\n        path.append(nums[i])\n        go(i + 1, path)\n"
                    "        path.pop()\ngo(0, [])\nprint(len(res))"),
        choice("Queens at (r1, c1) and (r2, c2) share a diagonal when:", ["r1 - c1 == r2 - c2 or r1 + c1 == r2 + c2",
                                                                         "r1 == r2", "c1 + c2 == 8"], 0,
               "Along a \\ diagonal r - c stays the same; along a / diagonal r + c stays the same."),
        choice("Combination sum lets you reuse numbers. The recursive call is:", ["dfs(i, ...)", "dfs(i + 1, ...)", "dfs(0, ...)"], 0,
               "Staying on i allows the same number again; starting from 0 would create reordered duplicates."),
        teach("How do you avoid duplicate results when the input has repeated numbers?",
              "Sort first, then at each level skip a number equal to the previous one at that same level "
              "(i > start and nums[i] == nums[i - 1]), so each distinct choice is tried once."),
    ],
}

LESSONS["graphs_2"] = {
    "title": "Graphs: Multi-Source BFS, Topo Sort & Union-Find",
    "goal": "Spread from many starts, order dependencies, and track connected groups.",
    "before": 286,
    "steps": [
        read("Your new toolbox",
             "- **Clone a graph**: a dict old → copy, filled during DFS.\n"
             "- **Multi-source BFS**: put ALL starts (every gate, every rotten orange) in the queue first; BFS levels = minutes or distance.\n"
             "- **Think in reverse**: flow inward from the oceans or borders instead of out from every cell.\n"
             "- **Topological sort (Kahn)**: count in-degrees, queue every node with 0, pop and decrement neighbours. "
             "Fewer nodes processed than exist = a cycle.\n"
             "- **Union-find**: `find` a node's root and `union` two roots; an edge between already-connected nodes forms a cycle.\n"
             "- **Word ladder**: BFS over words, linking words through patterns like `h*t`.",
             code="parent = list(range(n))\ndef find(x):\n    while parent[x] != x:\n        parent[x] = parent[parent[x]]  # path compression\n"
                  "        x = parent[x]\n    return x\ndef union(a, b):\n    ra, rb = find(a), find(b)\n    if ra == rb:\n        return False   # already connected: cycle\n"
                  "    parent[ra] = rb\n    return True"),
        trace("Course order: 0 before 1 and 2, both before 3", [
            F("array", ["0:0", "1:1", "2:1", "3:2"], "In-degrees (prerequisites). Only course 0 has none: queue it.", hi=[0],
              mem=M("queue / order", ["[0]", "[]"])),
            F("array", ["0:0", "1:0", "2:0", "3:2"], "Take 0. Courses 1 and 2 lose a prerequisite and drop to 0: queue them.", hi=[1, 2],
              mem=M("queue / order", ["[1, 2]", "[0]"])),
            F("array", ["0:0", "1:0", "2:0", "3:0"], "Take 1, then 2. Course 3 drops to 0.", hi=[3], mem=M("queue / order", ["[3]", "[0, 1, 2]"])),
            F("array", ["0:0", "1:0", "2:0", "3:0"], "Take 3. All 4 done, so no cycle. Order: 0, 1, 2, 3.", mem=M("queue / order", ["[]", "[0, 1, 2, 3]"])),
        ], intro="Repeatedly take a course whose prerequisites are all done."),
        choice("What does this print?", ["True False", "True True", "False False", "False True"], 0,
               "1 joined 0's group, 3 joined 2's group; the two groups were never connected.",
               code="parent = list(range(4))\ndef find(x):\n    while parent[x] != x:\n        x = parent[x]\n    return x\n"
                    "parent[find(1)] = find(0)\nparent[find(3)] = find(2)\nprint(find(1) == find(0), find(1) == find(3))"),
        choice("What does this print?", ["['*ot', 'h*t', 'ho*']", "['hot']", "['h*t']", "['*', '*', '*']"], 0,
               "Each pattern replaces one position with *. Words sharing a pattern differ by one letter.",
               code='w = "hot"\nprint([w[:i] + "*" + w[i + 1:] for i in range(len(w))])'),
        choice("Rotting oranges: why start BFS from every rotten orange at once?",
               ["They all spread at the same time, so each BFS level is one minute", "It uses less memory", "Order doesn't matter in BFS"], 0,
               "Running BFS from each one separately would get the timing wrong and repeat work."),
        choice("Kahn's algorithm processed 3 of 4 courses. That means:", ["There is a cycle: some courses can never be taken",
                                                                          "One course has no prerequisites", "The answer is 3"], 0,
               "Courses in a cycle never reach in-degree 0."),
        teach("When would you use union-find instead of DFS?",
              "When edges arrive one at a time and you need to know whether two nodes are already connected: count "
              "components, or detect the edge that creates a cycle, in nearly O(1) per edge."),
    ],
}

LESSONS["dp1_2"] = {
    "title": "1-D DP: Choose or Skip, Palindromes & LIS",
    "goal": "Learn the recurrences behind every 1-D DP quest.",
    "before": 198,
    "steps": [
        read("Your new toolbox",
             "- **Choose or skip**: `dp[i] = max(dp[i-1], dp[i-2] + nums[i])`. Houses in a circle: solve without the first, then without the last.\n"
             "- **Palindromes**: expand around each of the 2n - 1 centers.\n"
             "- **Decode ways**: add dp[i-1] for a valid single digit and dp[i-2] for a valid pair (10 to 26).\n"
             "- **Coin change**: `dp[a] = min(dp[a - c] + 1)` over coins.\n"
             "- **Max product**: track both the max AND the min; a negative number swaps them.\n"
             "- **Word break**: dp[i] is True if some word ends at i and dp[i - len(word)] is True.\n"
             "- **LIS**: O(n^2) DP, or O(n log n) with `bisect` on a list of tails.\n"
             "- **Equal subset sum**: the set of reachable sums (0/1 knapsack)."),
        trace("Rob houses [2, 7, 9, 3, 1] without robbing neighbours", [
            F("array", [2, 7, 9, 3, 1], "dp[0] = 2, dp[1] = max(2, 7) = 7.", hi=[0, 1], mem=M("dp", ["2, 7"])),
            F("array", [2, 7, 9, 3, 1], "House 9: skip it (7) or rob it (2 + 9 = 11). dp = 11.", hi=[2], mem=M("dp", ["2, 7, 11"])),
            F("array", [2, 7, 9, 3, 1], "House 3: max(11, 7 + 3) = 11.", hi=[3], mem=M("dp", ["2, 7, 11, 11"])),
            F("array", [2, 7, 9, 3, 1], "House 1: max(11, 11 + 1) = 12. Only the last two values matter, so O(1) space.", hi=[4],
              mem=M("dp", ["2, 7, 11, 11, 12"])),
        ], intro="At each house: the best without it, or the best two back plus it."),
        choice("What does this print?", ["12", "11", "13", "10"], 0, "The two variables are dp[i-2] and dp[i-1]: same answer as the table.",
               code="prev, cur = 0, 0\nfor x in [2, 7, 9, 3, 1]:\n    prev, cur = cur, max(cur, prev + x)\nprint(cur)"),
        choice("What does this print?", ["4", "3", "5", "8"], 0,
               "tails ends as [2, 3, 7, 18]: the longest increasing subsequence has length 4 (like 2, 3, 7, 101).",
               code="import bisect\ntails = []\nfor x in [10, 9, 2, 5, 3, 7, 101, 18]:\n    i = bisect.bisect_left(tails, x)\n"
                    "    if i == len(tails):\n        tails.append(x)\n    else:\n        tails[i] = x\nprint(len(tails))"),
        choice("What does this print?", ["True", "False"], 0,
               "The total is 22, and 1 + 5 + 5 = 11 is reachable, so the array splits into two equal halves.",
               code="sums = {0}\nfor x in [1, 5, 11, 5]:\n    sums |= {s + x for s in sums}\nprint(11 in sums)"),
        choice("Maximum product subarray: why track the minimum too?",
               ["A negative number times the most negative product can become the biggest", "To handle zeros only",
                "It isn't needed"], 0,
               "-2 × -6 = 12: yesterday's minimum can be today's maximum."),
        teach("How do you turn 'choose or skip' into a DP?",
              "At each item the best answer is the better of skipping it (the previous best) or taking it (its value "
              "plus the best answer that's still allowed), so dp[i] = max(dp[i-1], dp[i-2] + nums[i])."),
    ],
}

LESSONS["intervals_2"] = {
    "title": "Intervals: Greedy by End & Meeting Rooms",
    "goal": "Count removals, rooms and query answers over intervals.",
    "before": 435,
    "steps": [
        read("Your new toolbox",
             "- **Fewest removals so nothing overlaps**: sort by END and keep each interval that starts after the last kept end.\n"
             "- **Can one person attend everything?** Sort by start; every start must be ≥ the previous end.\n"
             "- **How many rooms?** A min-heap of end times: free the room that ends first if it's done, push the new end. Heap size = rooms.\n"
             "- **Answering queries**: sort the queries too and sweep both together with a heap."),
        trace("Rooms for [0,30] [5,10] [15,20]", [
            F("array", ["[0,30]", "[5,10]", "[15,20]"], "Meeting 1 takes a room ending at 30.", hi=[0], mem=M("room ends", ["30"])),
            F("array", ["[0,30]", "[5,10]", "[15,20]"], "Starts at 5; the earliest end is 30, so nobody's free. New room.", hi=[1],
              mem=M("room ends", ["10", "30"])),
            F("array", ["[0,30]", "[5,10]", "[15,20]"], "Starts at 15; the room ending at 10 is free. Reuse it. 2 rooms total.", hi=[2],
              mem=M("room ends", ["20", "30"])),
        ], intro="The heap's top is the room that frees up soonest."),
        choice("What does this print?", ["1", "0", "2", "3"], 0,
               "Sorted by end: [1,2], [2,3], [1,3], [3,4]. Only [1,3] overlaps what we keep.",
               code="iv = sorted([[1, 2], [2, 3], [3, 4], [1, 3]], key=lambda x: x[1])\nend, removed = float(\"-inf\"), 0\n"
                    "for s, e in iv:\n    if s >= end:\n        end = e\n    else:\n        removed += 1\nprint(removed)"),
        choice("What does this print?", ["2", "3", "1"], 0, "The heap holds the end times of rooms in use.",
               code="import heapq\nrooms = []\nfor s, e in sorted([[0, 30], [5, 10], [15, 20]]):\n    if rooms and rooms[0] <= s:\n"
                    "        heapq.heappop(rooms)\n    heapq.heappush(rooms, e)\nprint(len(rooms))"),
        choice("For the fewest removals, why sort by END rather than start?",
               ["Keeping the interval that finishes earliest leaves the most room for the rest", "Ends are always smaller",
                "Sorting by start is slower"], 0,
               "A long interval that starts early could block many short ones."),
        teach("How do you count the meeting rooms needed?",
              "Sort meetings by start and keep a min-heap of end times. For each meeting, pop the earliest end if that "
              "room is already free, then push this meeting's end. The heap's biggest size is the answer."),
    ],
}

LESSONS["greedy_2"] = {
    "title": "Greedy: Jumps, Gas & Partitions",
    "goal": "Learn the greedy arguments behind the rest of the Greedy quests.",
    "before": 45,
    "steps": [
        read("Your new toolbox",
             "- **Fewest jumps**: treat it like BFS levels: inside the current reach, find the farthest next reach. Each level is one jump.\n"
             "- **Gas station**: if total gas < total cost, it's impossible. Otherwise the start is just after the last spot where the tank went negative.\n"
             "- **Hand of straights**: Counter; always start a group at the smallest card left.\n"
             "- **Merge triplets**: throw away triplets that exceed the target anywhere, then check that the rest cover each value.\n"
             "- **Partition labels**: record each letter's last index; cut when i reaches the farthest last index seen.\n"
             "- **'*' parentheses**: track the range [low, high] of possible open brackets."),
        trace('Partition "abacbd" so each letter is in one part', [
            F("array", list("abacbd"), "Last positions: a→2, b→4, c→3, d→5. 'a': the part must reach index 2.", hi=[0], mem=M("end", ["2"])),
            F("array", list("abacbd"), "'b' at 1 pushes the end to 4.", hi=[1], mem=M("end", ["4"])),
            F("array", list("abacbd"), "'a', 'c' stay inside. At i = 4 = end: cut! First part has length 5.", hi=[2, 3, 4],
              mem=M("end / parts", ["4", "[5]"])),
            F("array", list("abacbd"), "'d' ends at 5: cut. Answer [5, 1].", hi=[5], mem=M("end / parts", ["5", "[5, 1]"])),
        ], intro="A part can't end before every letter in it has appeared for the last time."),
        choice("What does this print?", ["3", "0", "2"], 0,
               "Later positions overwrite earlier ones, so the dict holds each letter's LAST index.",
               code='s = "abca"\nprint({c: i for i, c in enumerate(s)}["a"])'),
        choice("What does this print?", ["3", "0", "4", "1"], 0,
               "The tank goes negative at stations 0, 1 and 2, so the start moves past each. From 3 the tank never drops.",
               code="gas, cost = [1, 2, 3, 4, 5], [3, 4, 5, 1, 2]\ntank, start = 0, 0\nfor i in range(len(gas)):\n"
                    "    tank += gas[i] - cost[i]\n    if tank < 0:\n        tank, start = 0, i + 1\nprint(start)"),
        choice("'*' can be '(', ')' or nothing. To check the string, track:", ["The lowest and highest possible open count",
                                                                              "Only the number of stars", "A stack of stars"], 0,
               "If high ever drops below 0 it's invalid; at the end, low must be 0."),
        choice("Hand of straights: why start each group at the smallest card left?",
               ["The smallest card can only be the START of a group", "Small cards are rarer", "It's random"], 0,
               "Nothing smaller is left to come before it, so the choice is forced. That makes the greedy safe."),
        teach("Why does the gas-station greedy work?",
              "If the tank goes negative between start and i, no station in that stretch can be a valid start, so jump "
              "to i + 1. If total gas ≥ total cost, the final start works."),
    ],
}

LESSONS["adv_graphs_2"] = {
    "title": "Advanced Graphs: MST, Euler Paths & K Stops",
    "goal": "Connect everything cheaply, use every edge once, and limit the stops.",
    "before": 332,
    "steps": [
        read("Your new toolbox",
             "- **Use every edge once** (an itinerary): Hierholzer's algorithm: DFS, add a node after its edges run out, reverse at the end. Sort destinations for lexical order.\n"
             "- **Minimum spanning tree**: Prim = a heap of `(cost, node)`, always adding the cheapest edge to a new node. Kruskal = sorted edges + union-find.\n"
             "- **Minimize the highest point on a path**: Dijkstra where a path's cost is its max, not its sum.\n"
             "- **Alien dictionary**: compare neighbouring words; the first different letters give an edge; topological sort. A word before its own prefix is invalid.\n"
             "- **At most K stops**: Bellman-Ford for K + 1 rounds, relaxing from a COPY of the previous round's prices."),
        trace("Prim: connect A, B, C, D (A-B 1, A-C 3, B-C 1, C-D 4)", [
            F("array", ["A", "B", "C", "D"], "Start at A. Heap: (1, B), (3, C).", hi=[0], mem=M("cost / heap", ["0", "(1,B) (3,C)"])),
            F("array", ["A", "B", "C", "D"], "Cheapest is B (1). Add its edge to C: (1, C).", hi=[0, 1], mem=M("cost / heap", ["1", "(1,C) (3,C)"])),
            F("array", ["A", "B", "C", "D"], "Take C for 1. Add (4, D).", hi=[0, 1, 2], mem=M("cost / heap", ["2", "(3,C) (4,D)"])),
            F("array", ["A", "B", "C", "D"], "(3, C) is stale since C is already in: skip. Take D for 4. Total 6, with V - 1 = 3 edges.",
              hi=[0, 1, 2, 3], mem=M("cost / heap", ["6", "—"])),
        ], intro="Grow the tree by its cheapest edge to an outside node."),
        choice("What does this print?", ["500", "200", "inf", "100"], 0,
               "With one round (no stops), B→C can't use the B price from this same round, so only the direct 500 flight counts.",
               code='prices = {"A": 0, "B": float("inf"), "C": float("inf")}\nflights = [("A", "B", 100), ("B", "C", 100), ("A", "C", 500)]\n'
                    "for _ in range(1):\n    tmp = dict(prices)\n    for u, v, w in flights:\n        if prices[u] + w < tmp[v]:\n"
                    "            tmp[v] = prices[u] + w\n    prices = tmp\nprint(prices[\"C\"])"),
        choice("A minimum spanning tree over V nodes has how many edges?", ["V - 1", "V", "V^2", "2V"], 0,
               "A tree connecting V nodes always has exactly V - 1 edges."),
        choice("Alien words in sorted order: 'wrt', 'wrf'. What does that tell you?", ["'t' comes before 'f'", "'w' comes before 'r'",
                                                                                     "Nothing"], 0,
               "They match until index 2, so the first difference orders t before f."),
        teach("Why does Bellman-Ford copy the prices each round when stops are limited?",
              "Each round should add at most one more flight. Updating from a copy of last round's prices stops a "
              "route from chaining several new flights within a single round."),
    ],
}

LESSONS["dp2_2"] = {
    "title": "2-D DP: States, Knapsacks & Edit Distance",
    "goal": "Learn the recurrences behind the hardest DP quests.",
    "before": 309,
    "steps": [
        read("Your new toolbox",
             "- **State machines**: stock with cooldown has states hold / sold / rest each day.\n"
             "- **Count combinations** (coin change II): loop coins OUTSIDE, amounts inside, so order doesn't matter.\n"
             "- **Target sum**: a dict of sum → number of ways, updated per number.\n"
             "- **Two strings → dp[i][j] on prefixes**: interleaving, distinct subsequences, edit distance.\n"
             "- **Edit distance**: same letter → dp[i-1][j-1]; otherwise 1 + min(insert, delete, replace).\n"
             "- **Longest path in a grid**: DFS + `@cache`.\n"
             "- **Burst balloons**: choose the LAST balloon to burst in each range (interval DP).\n"
             "- **Regex '*'**: zero copies (skip two pattern characters) or one more (if the current character matches)."),
        trace('Edit distance "ab" to "b"', [
            F("grid", [[0, 1], [1, ""], [2, ""]], "Rows: '', 'a', 'ab'. Columns: '', 'b'. Turning anything into '' costs its length.",
              hi=[[0, 0], [0, 1], [1, 0], [2, 0]]),
            F("grid", [[0, 1], [1, 1], [2, ""]], "'a' vs 'b': different. 1 + min(left 1, up 1, diagonal 0) = 1.", hi=[[1, 1]]),
            F("grid", [[0, 1], [1, 1], [2, 1]], "'ab' vs 'b': last letters match, so copy the diagonal (1). Answer: 1 (delete 'a').",
              hi=[[2, 1]]),
        ], intro="dp[i][j] = cost to turn the first i letters into the first j letters."),
        choice("What does this print?", ["4", "3", "5", "9"], 0,
               "Ways to make 5 from 1, 2, 5: 5, 2+2+1, 2+1+1+1, 1+1+1+1+1. Coins outside means each combination is counted once.",
               code="amount, coins = 5, [1, 2, 5]\ndp = [1] + [0] * amount\nfor c in coins:\n    for a in range(c, amount + 1):\n"
                    "        dp[a] += dp[a - c]\nprint(dp[amount])"),
        choice("What does this print?", ["3", "1", "2", "8"], 0,
               "+1 +1 -1 in any order: three ways to reach 1.",
               code="from collections import Counter\nways = Counter({0: 1})\nfor x in [1, 1, 1]:\n    nxt = Counter()\n"
                    "    for s, w in ways.items():\n        nxt[s + x] += w\n        nxt[s - x] += w\n    ways = nxt\nprint(ways[1])"),
        choice("Edit distance when the letters differ. Fill the blank:", ["dp[i-1][j-1]", "dp[i][j]", "0", "dp[i+1][j+1]"], 0,
               "Insert (left), delete (up) or replace (diagonal), each costing 1.",
               code="dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], ___)"),
        choice("Coin change II: why loop over coins on the OUTSIDE?",
               ["So 1+2 and 2+1 count as the same combination", "It's faster", "So the largest coins are used first"], 0,
               "Amount-outside would count every ordering separately (that's a different problem)."),
        teach("How do you set up a DP over two strings?",
              "Let dp[i][j] be the answer for the first i characters of one string and the first j of the other. Fill "
              "it from smaller prefixes: whether the last characters match decides which neighbouring cells you use."),
    ],
}

LESSONS["bits_2"] = {
    "title": "Bits: Counting, Reversing & Adding",
    "goal": "Count, reverse and add with nothing but bit operations.",
    "before": 338,
    "steps": [
        read("Your new toolbox",
             "- **Count bits for 0..n**: `bits[i] = bits[i >> 1] + (i & 1)`.\n"
             "- **Reverse bits**: 32 times: `res = (res << 1) | (n & 1)`, then `n >>= 1`.\n"
             "- **Missing number**: XOR every index and every value; the pairs cancel.\n"
             "- **Add without +**: sum without carry = `a ^ b`, carry = `(a & b) << 1`; repeat until the carry is 0. "
             "In Python, mask with `0xFFFFFFFF` and convert back for negatives.\n"
             "- **Reverse an integer**: check it stays in the 32-bit range [-2^31, 2^31 - 1]."),
        trace("Add 5 + 3 without +", [
            F("array", ["101", "011"], "a ^ b = 110 (sum without carry). (a & b) << 1 = 010 (the carry).", mem=M("a / b", ["110", "010"])),
            F("array", ["110", "010"], "Repeat: a ^ b = 100, carry = 100.", mem=M("a / b", ["100", "100"])),
            F("array", ["100", "100"], "Repeat: a ^ b = 000, carry = 1000.", mem=M("a / b", ["000", "1000"])),
            F("array", ["000", "1000"], "a ^ b = 1000, carry = 0. Done: 0b1000 = 8.", mem=M("result", ["1000 = 8"])),
        ], intro="XOR adds without carrying; AND finds the carries."),
        choice("What does this print?", ["[0, 1, 1, 2, 1, 2]", "[0, 1, 2, 3, 4, 5]", "[0, 1, 1, 1, 1, 2]", "[1, 1, 2, 1, 2, 2]"], 0,
               "i >> 1 drops the last bit (already counted), and i & 1 adds it back if it's 1.",
               code="bits = [0] * 6\nfor i in range(1, 6):\n    bits[i] = bits[i >> 1] + (i & 1)\nprint(bits)"),
        choice("What does this print?", ["2", "3", "0", "1"], 0,
               "Indexes 0..3 and values 3, 0, 1 cancel in pairs; only the missing 2 remains.",
               code="nums = [3, 0, 1]\nx = len(nums)\nfor i, v in enumerate(nums):\n    x ^= i ^ v\nprint(x)"),
        choice("What does this print?", ["6 2", "8 0", "6 1", "2 6"], 0, "101 ^ 011 = 110 = 6; 101 & 011 = 001, shifted = 010 = 2.",
               code="print(5 ^ 3, (5 & 3) << 1)"),
        choice("Why mask with 0xFFFFFFFF in Python bit problems?", ["Python ints never overflow, so the mask imitates 32-bit numbers",
                                                                    "It makes code faster", "To convert to strings"], 0,
               "Without it, adding a negative number with XOR/carry loops forever."),
        teach("How do you add two numbers without + or -?",
              "XOR gives the sum without carries and AND shifted left gives the carries. Repeat with those two until "
              "the carry is 0; in Python, mask to 32 bits."),
    ],
}

LESSONS["math_2"] = {
    "title": "Math: Spirals, Markers & Cycles",
    "goal": "Learn the matrix and number tricks behind the remaining Math & Geometry quests.",
    "before": 54,
    "steps": [
        read("Your new toolbox",
             "- **Spiral order**: keep top, bottom, left, right; walk an edge, then shrink that boundary.\n"
             "- **Set matrix zeroes in O(1) space**: use the first row and column as markers.\n"
             "- **Happy number**: repeated digit-square sums reach 1 or loop. Detect the loop with a set (or fast/slow).\n"
             "- **Plus one / multiply strings**: grade-school math from the right with a carry. In multiplication, digits i and j "
             "land at positions i + j and i + j + 1.\n"
             "- **Count squares**: treat each stored point as a diagonal corner and look up the other two corners in a Counter."),
        trace("Spiral order of a 3x3 matrix", [
            F("grid", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "Top row left to right: 1 2 3. Then top moves down.", hi=[[0, 0], [0, 1], [0, 2]]),
            F("grid", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "Right column down: 6 9. Right moves left.", hi=[[1, 2], [2, 2]]),
            F("grid", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "Bottom row right to left: 8 7. Left column up: 4.", hi=[[2, 1], [2, 0], [1, 0]]),
            F("grid", [[1, 2, 3], [4, 5, 6], [7, 8, 9]], "The boundaries close in on 5. Order: 1 2 3 6 9 8 7 4 5.", hi=[[1, 1]]),
        ], intro="Walk an edge, then pull that wall in."),
        choice("What does this print?", ["82 68", "82 100", "19 82", "68 100"], 0, "1² + 9² = 82, then 8² + 2² = 68.",
               code="def nxt(n):\n    return sum(int(d) ** 2 for d in str(n))\n\nprint(nxt(19), nxt(82))"),
        choice("What does this print?", ["[2, 0, 0]", "[1, 9, 10]", "[1, 0, 0, 0]", "[2, 9, 9]"], 0,
               "The 9s roll over to 0 and carry; the 1 becomes 2 and the loop stops.",
               code="digits = [1, 9, 9]\nfor i in range(len(digits) - 1, -1, -1):\n    if digits[i] < 9:\n        digits[i] += 1\n        break\n"
                    "    digits[i] = 0\nelse:\n    digits = [1] + digits\nprint(digits)"),
        choice("Multiplying digit i of one number by digit j of another adds to which positions of the result?",
               ["i + j and i + j + 1", "i and j", "i * j"], 0,
               "Like long multiplication: the product's ones digit goes to i + j + 1 and its carry to i + j."),
        choice("Set matrix zeroes with O(1) extra space:", ["Use the first row and column as markers", "Copy the matrix",
                                                            "Store every zero in a list"], 0,
               "Mark row i and column j in the matrix itself, then zero them out in a second pass."),
        teach("How do you walk a matrix in spiral order?",
              "Keep four boundaries. Walk the top row, right column, bottom row and left column, shrinking each "
              "boundary after its edge, until they cross."),
    ],
}


# =====================================================================================================
# Python Bootcamp: for players who have never coded. Required on the beginner track before the prologue,
# optional otherwise. One idea per card; every quiz has a hint for a wrong first guess.
# =====================================================================================================

BOOTCAMP = ["py_1", "py_2", "py_3", "py_4"]

LESSONS["py_1"] = {
    "title": "Bootcamp 1: Variables, Lists & Loops",
    "goal": "The building blocks every quest uses. No experience needed.",
    "pattern": "bootcamp", "before": None,
    "steps": [
        read("Variables are labels",
             "`x = 5` stores the value 5 under the name `x`.\n\n"
             "`x = x + 1` reads x, adds 1, and stores 6 back in x. `print(x)` shows it on screen.",
             code="x = 5\nx = x + 1\nprint(x)   # 6"),
        read("Lists hold many values",
             "`nums = [4, 8, 15]` is a **list**: values in order.\n\n"
             "Each spot has an **index**, and counting starts at **0**: `nums[0]` is 4, `nums[2]` is 15. "
             "`nums[-1]` is always the last one. `len(nums)` is how many there are: 3.",
             code="nums = [4, 8, 15]\nprint(nums[0], nums[-1], len(nums))   # 4 15 3"),
        trace("A for loop visits every item", [
            F("array", [4, 8, 15], "`total = 0` before the loop. Then `for x in nums:` runs the indented line once per item.",
              mem=M("total", ["0"])),
            F("array", [4, 8, 15], "First pass: x is 4. `total = total + x` makes total 4.", hi=[0], mem=M("x / total", ["4", "4"])),
            F("array", [4, 8, 15], "Second pass: x is 8. total becomes 12.", hi=[1], mem=M("x / total", ["8", "12"])),
            F("array", [4, 8, 15], "Last pass: x is 15. total becomes 27. The list is used up, so the loop stops.", hi=[2],
              mem=M("x / total", ["15", "27"])),
        ], intro="Press STEP to watch the loop add up the list."),
        choice("What does this print?", ["8", "4", "15", "An error"], 0,
               "Indexes start at 0, so nums[1] is the SECOND item.",
               code="nums = [4, 8, 15]\nprint(nums[1])", hint="Count positions from 0, not 1."),
        read("range(n) counts for you",
             "`for i in range(3):` gives i = 0, then 1, then 2. It stops **before** 3.\n\n"
             "`for i in range(len(nums)):` walks the positions of a list, so you can use `nums[i]`.",
             code="for i in range(3):\n    print(i)   # 0, 1, 2"),
        choice("What does this print?", ["6", "10", "4", "0"], 0,
               "range(4) is 0, 1, 2, 3, and 0 + 1 + 2 + 3 = 6.",
               code="total = 0\nfor i in range(4):\n    total = total + i\nprint(total)",
               hint="range(4) stops before 4. Write the numbers down, then add them."),
        choice("nums = [5, 6, 7]. Which gets the last item?", ["nums[-1]", "nums[3]", "nums.last", "nums[len(nums)]"], 0,
               "-1 counts from the end. nums[3] would crash: with 3 items the indexes are 0, 1, 2.",
               hint="With 3 items, what's the biggest index that exists?"),
        teach("What does `for x in nums:` do?",
              "It runs the indented code once for each item in nums, with x set to that item each time."),
    ],
}

LESSONS["py_2"] = {
    "title": "Bootcamp 2: If, Functions & Return",
    "goal": "Make decisions and package code into reusable recipes.",
    "pattern": "bootcamp", "before": None,
    "steps": [
        read("if makes decisions",
             "`if x > 10:` runs the indented lines only when the condition is true. `else:` covers the other case.\n\n"
             "`==` **compares** (is it equal?). A single `=` **stores** a value. Mixing them up is the #1 beginner bug.",
             code='if x > 10:\n    print("big")\nelse:\n    print("small")'),
        read("Indentation matters",
             "Python uses 4 spaces of indentation to show what's **inside** an if, a loop or a function. "
             "Lines that line up belong together."),
        read("Functions are recipes",
             "`def double(n):` defines a recipe named double that takes an input n.\n\n"
             "`return n * 2` hands a value **back**. `double(4)` gives 8.",
             code="def double(n):\n    return n * 2\n\nprint(double(4))   # 8"),
        trace("What happens when you call is_even(7)", [
            F("array", [7], "Python jumps into the function with n = 7.", mem=M("n", ["7"])),
            F("array", [7], "`n % 2` is the remainder after dividing by 2: 7 % 2 is 1.", mem=M("n / n % 2", ["7", "1"])),
            F("array", [7], "`1 == 0` is False, so the function returns False and jumps back to where it was called.",
              mem=M("returns", ["False"])),
        ], intro="def is_even(n):  return n % 2 == 0"),
        choice("What does this print?", ["True", "False", "0", "2"], 0, "4 % 2 is 0 (no remainder), and 0 == 0 is True.",
               code="x = 4\nprint(x % 2 == 0)", hint="% gives the remainder. What's left over when you split 4 into 2s?"),
        choice("What does this print?", ["big small", "small big", "big big", "small small"], 0,
               "f(5): 5 > 3, so it returns 'big' right away. f(2) skips the if and returns 'small'.",
               code='def f(n):\n    if n > 3:\n        return "big"\n    return "small"\n\nprint(f(5), f(2))',
               hint="A return ends the function immediately. Try f(5) first, then f(2)."),
        read("return, not print",
             "`print` only shows text on the screen. `return` hands the value back to whoever called the function.\n\n"
             "**LeetCode checks what you return.** Printing the answer doesn't count."),
        choice("LeetCode wants your function to give back True. The last line should be:",
               ["return True", "print(True)", "answer = True", "True"], 0,
               "LeetCode calls your function and checks the value it returns.",
               hint="Which one hands the value back to the caller?"),
        teach("What's the difference between print and return?",
              "print only shows something on the screen; return ends the function and hands a value back to the "
              "code that called it. LeetCode only sees what you return."),
    ],
}

LESSONS["py_3"] = {
    "title": "Bootcamp 3: Sets & Dicts",
    "goal": "Two tools that make code fast: remember things and look them up instantly.",
    "pattern": "bootcamp", "before": None,
    "steps": [
        read("A set: a bag with no repeats",
             "`seen = set()` makes an empty set. `seen.add(3)` puts 3 in. Adding 3 again does nothing.\n\n"
             "`3 in seen` asks \"is 3 in here?\" and answers instantly, even with a million items.",
             code="seen = set()\nseen.add(3)\nprint(3 in seen, 9 in seen)   # True False"),
        read("A dict: a lookup table",
             "A **dict** maps a **key** to a **value**, like a contact list maps names to numbers.\n\n"
             "`ages = {\"ana\": 19}`. `ages[\"ana\"]` gives 19. `ages[\"bo\"] = 20` adds a new entry. "
             "`\"bo\" in ages` checks the keys.",
             code='ages = {"ana": 19}\nages["bo"] = 20\nprint(ages["ana"], "bo" in ages)   # 19 True'),
        trace('Counting letters in "aba" with a dict', [
            F("array", list("aba"), "`counts = {}`: empty to start.", mem=M("counts", ["{}"])),
            F("array", list("aba"), "'a': not there yet, so `counts.get('a', 0)` is 0. Store 0 + 1.", hi=[0],
              mem=M("counts", ["{'a': 1}"])),
            F("array", list("aba"), "'b': new too. Store 1.", hi=[1], mem=M("counts", ["{'a': 1, 'b': 1}"])),
            F("array", list("aba"), "'a' again: get gives 1, so store 2. One pass, and every count is ready.", hi=[2],
              mem=M("counts", ["{'a': 2, 'b': 1}"])),
        ], intro="counts[ch] = counts.get(ch, 0) + 1"),
        choice("What does this print?", ["3", "4", "2", "{1, 2, 3}"], 0, "The set keeps one copy of each: {1, 2, 3}, so 3 items.",
               code="s = set([1, 2, 2, 3])\nprint(len(s))", hint="A set throws away repeats. How many DIFFERENT numbers are there?"),
        choice("What does this print?", ["2", "1", "3", "0"], 0,
               "'n' shows up twice in banana, so its count ends at 2.",
               code='counts = {}\nfor ch in "banana":\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts["n"])',
               hint="Count the n's in banana."),
        choice("Which checks whether 7 is a key in the dict d?", ["7 in d", "d.has(7)", "d[7] == True", "7 == d"], 0,
               "`in` works on sets, dicts and lists. On a dict it checks the keys, instantly.",
               hint="It's the same word you used to check a set."),
        teach("When would you use a set instead of a list?",
              "When you need to check quickly whether you've seen something, or remove repeats. Checking a set is "
              "instant; checking a list means looking through every item."),
    ],
}

LESSONS["py_4"] = {
    "title": "Bootcamp 4: Your First LeetCode Answer",
    "goal": "Decode LeetCode's code template and know exactly where your code goes.",
    "pattern": "bootcamp", "before": None,
    "steps": [
        read("What LeetCode hands you",
             "Every problem opens with a template like this. You fill in the body.\n\n"
             "`class Solution:` is just a wrapper. **Ignore `self`**; it's a Python detail you don't need yet.",
             code="class Solution:\n    def hasNegative(self, nums: List[int]) -> bool:\n        # your code goes here"),
        read("Read the labels",
             "`nums: List[int]` means your input, nums, is a list of whole numbers.\n\n"
             "`-> bool` means you must **return** True or False. `-> int` would mean a whole number, `-> List[int]` a list."),
        trace("A full answer: does nums have a negative number?", [
            F("array", [3, -1, 4], "`for x in nums:` x is 3. `if x < 0:` no.", hi=[0]),
            F("array", [3, -1, 4], "x is -1. It's below 0, so `return True` ends the function right here.", hi=[1],
              mem=M("returns", ["True"])),
            F("array", [3, 1, 4], "With [3, 1, 4] the loop finds nothing, finishes, and the line after it runs: `return False`.",
              mem=M("returns", ["False"])),
        ], intro="for x in nums:\n    if x < 0:\n        return True\nreturn False"),
        choice("What does this print?", ["False", "True", "None", "An error"], 0,
               "No item is below 0, so the loop ends and `return False` runs.",
               code="class Solution:\n    def hasNegative(self, nums: list[int]) -> bool:\n        for x in nums:\n            if x < 0:\n"
                    "                return True\n        return False\n\nprint(Solution().hasNegative([3, 1, 4]))",
               hint="Does the if ever fire? If not, which line runs after the loop?"),
        choice("A template ends with `-> int`. What must your code return?", ["A whole number", "True or False", "A list",
                                                                            "Nothing, just print it"], 0,
               "The arrow tells you the type of the answer.", hint="int is short for integer."),
        read("Run, Submit, repeat",
             "Press **Run** to try LeetCode's examples. When they pass, press **Submit** to test on hidden, much bigger inputs.\n\n"
             "**Time Limit Exceeded** means your idea is right but too slow. That's what the next lesson, Big-O, is about."),
        choice("Your code passes the examples, but Submit says Time Limit Exceeded. That means:",
               ["It's correct but too slow on big inputs", "Your syntax is wrong", "LeetCode is broken"], 0,
               "Slow-but-correct is a great first step. Then you make it fast.", hint="Read the message: it's about time."),
        teach("In your own words: what goes inside a LeetCode method?",
              "Code that uses the inputs, like nums, to work out the answer and then RETURNS it, in the type the "
              "arrow says. Printing doesn't count."),
    ],
}


# ---------- metadata: which region each lesson belongs to, and which quest it must come before ----------
from curriculum import PATTERNS as _PATTERNS, PROBLEMS as _PROBLEMS, PROBLEM_BY_ID as _PROBLEM_BY_ID  # noqa: E402

_ORDER = {p["id"]: [q["id"] for q in _PROBLEMS if q["pattern"] == p["id"]] for p in _PATTERNS}
LESSONS["prologue"].update(pattern=None, before=None)
for _p in _PATTERNS:
    LESSONS[_p["id"]].update(pattern=_p["id"], before=_ORDER[_p["id"]][0])
for _lid, _l in LESSONS.items():
    if _l.get("pattern") is None and _lid != "prologue":
        _l["pattern"] = _PROBLEM_BY_ID[_l["before"]]["pattern"]


def region_lessons(pattern_id: str) -> list[str]:
    """A region's lessons in roadmap order (by the quest each must come before)."""
    ids = [lid for lid, l in LESSONS.items() if l["pattern"] == pattern_id]
    return sorted(ids, key=lambda lid: _ORDER[pattern_id].index(LESSONS[lid]["before"]))


def required_lessons(pid: int) -> list[str]:
    """Every lesson that must be finished before quest `pid`: the prologue, then each region lesson up to it."""
    pat = _PROBLEM_BY_ID[pid]["pattern"]
    at = _ORDER[pat].index(pid)
    return ["prologue"] + [lid for lid in region_lessons(pat) if _ORDER[pat].index(LESSONS[lid]["before"]) <= at]


def bite_size(steps: list, per: int = 2) -> list:
    """Split long bullet-list cards into one-idea-at-a-time cards (at most `per` bullets each).

    Built for short attention spans: a wall of six techniques becomes three quick cards. Example code goes
    on the card whose bullets share the most words with it.
    """
    import re
    out = []
    for s in steps:
        lines = s.get("text", "").split("\n") if s["type"] == "read" else []
        idx = [i for i, ln in enumerate(lines) if ln.startswith("- ")]
        if (len(idx) <= per + 1 or idx != list(range(idx[0], idx[-1] + 1))
                or sum(len(lines[i].split()) for i in idx) < 60):   # short lists (like a ladder) read best whole
            out.append(s)
            continue
        head = "\n".join(lines[:idx[0]]).strip()
        tail = "\n".join(lines[idx[-1] + 1:]).strip()
        chunks = [[lines[i] for i in idx[k:k + per]] for k in range(0, len(idx), per)]
        words = lambda t: set(re.findall(r"[A-Za-z_]{3,}", t.lower()))
        home = (max(range(len(chunks)), key=lambda k: len(words("\n".join(chunks[k])) & words(s["code"])))
                if s.get("code") else None)
        for k, c in enumerate(chunks):
            text = "\n".join(c)
            if k == 0 and head:
                text = head + "\n\n" + text
            if k == len(chunks) - 1 and tail:
                text += "\n\n" + tail
            out.append(read(f"{s['title']} ({k + 1}/{len(chunks)})", text, s["code"] if k == home else None))
    return out
