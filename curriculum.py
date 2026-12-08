"""Static curriculum: the NeetCode 150 roadmap as a game world.

Each pattern is a location on the overworld. `prereqs` mirrors the NeetCode
roadmap graph. `spells` are the Python idioms that pattern teaches.
`ambush` are short original prompts used for offline pattern-recognition rounds.
"""

PATTERNS = [
    {
        "id": "arrays", "name": "Arrays & Hashing", "place": "Hashfield Village",
        "prereqs": [], "pos": [5, 13], "building": "house",
        "lore": "Every journey starts here. Villagers trade memory for speed: a dict remembers what you have seen.",
        "tells": ["'contains duplicate', 'seen before'", "counting frequencies", "grouping things by a shared key", "O(n) required where brute force is O(n^2)"],
        "spells": [
            {"name": "set() membership", "code": "seen = set()\nfor x in nums:\n    if x in seen:\n        return True\n    seen.add(x)", "note": "`x in set` is O(1) average; `x in list` is O(n)."},
            {"name": "dict lookup", "code": "idx = {}\nfor i, x in enumerate(nums):\n    if target - x in idx:\n        return [idx[target - x], i]\n    idx[x] = i", "note": "enumerate gives (index, value) pairs. Store what you need to look up later."},
            {"name": "Counter", "code": "from collections import Counter\nCounter(s) == Counter(t)\nCounter(nums).most_common(k)", "note": "Counts anything iterable. most_common(k) returns the top k (value, count) pairs."},
            {"name": "defaultdict(list)", "code": "from collections import defaultdict\ngroups = defaultdict(list)\nfor w in words:\n    groups[tuple(sorted(w))].append(w)\nreturn list(groups.values())", "note": "No KeyError on first access. Dict keys must be hashable: use tuple, not list."},
        ],
        "ambush": [
            {"s": "Given a list of words, return the words bucketed so that each bucket holds words built from exactly the same letters.", "tell": "grouping by a shared key (sorted letters) -> dict of lists"},
            {"s": "An array of integers is given. Report whether any value appears at least twice. Aim for linear time.", "tell": "'seen before' in O(n) -> set"},
        ],
    },
    {
        "id": "two_pointers", "name": "Two Pointers", "place": "Twin Bridges",
        "prereqs": ["arrays"], "pos": [11, 8], "building": "bridge",
        "lore": "Two guards walk toward each other across the bridge, and each step rules out a whole row of possibilities.",
        "tells": ["sorted array + target sum / pair / triplet", "palindrome check", "in-place with O(1) extra space", "'container', 'area between'"],
        "spells": [
            {"name": "converging pointers", "code": "l, r = 0, len(nums) - 1\nwhile l < r:\n    s = nums[l] + nums[r]\n    if s == target: return [l, r]\n    if s < target: l += 1\n    else: r -= 1", "note": "Tuple assignment sets both at once. Works because the array is sorted."},
            {"name": "str helpers", "code": "c.isalnum()\nc.lower()\ns[::-1]", "note": "s[::-1] reverses a string, but costs O(n) extra memory; pointers don't."},
            {"name": "skip duplicates", "code": "nums.sort()\nfor i, a in enumerate(nums):\n    if i > 0 and a == nums[i - 1]:\n        continue", "note": "list.sort() is in place and returns None. sorted(x) returns a new list."},
        ],
        "ambush": [
            {"s": "A sorted list of integers and a target are given. Find two positions whose values add up to the target using constant extra memory.", "tell": "sorted + pair sum + O(1) space"},
            {"s": "Decide if a sentence reads the same forwards and backwards once you ignore punctuation and letter case.", "tell": "palindrome -> pointers from both ends"},
        ],
    },
    {
        "id": "stack", "name": "Stack", "place": "Stackstone Tower",
        "prereqs": ["arrays"], "pos": [11, 19], "building": "tower",
        "lore": "The tower only lets you touch the top stone. Last in, first out, and somehow that is exactly enough.",
        "tells": ["matching brackets / nesting", "'next greater', 'next warmer', 'previous smaller'", "evaluate an expression", "undo / most recent first"],
        "spells": [
            {"name": "list as stack", "code": "stack = []\nstack.append(x)   # push\nstack.pop()       # pop, O(1)\nstack[-1]         # peek", "note": "Use append/pop on the END. pop(0) is O(n)."},
            {"name": "monotonic stack", "code": "res = [0] * len(t)\nstack = []  # indices, temps decreasing\nfor i, x in enumerate(t):\n    while stack and t[stack[-1]] < x:\n        j = stack.pop()\n        res[j] = i - j\n    stack.append(i)", "note": "Store indices, not values, when you need distances."},
            {"name": "bracket map", "code": "pairs = {')': '(', ']': '[', '}': '{'}", "note": "A dict from closer to opener makes the check a single lookup."},
        ],
        "ambush": [
            {"s": "For each day's price in a list, report how many days you must wait until a strictly higher price appears.", "tell": "'next greater' -> monotonic stack"},
            {"s": "Check whether a string of (), [] and {} characters is properly nested and closed.", "tell": "matching / nesting -> stack"},
        ],
    },
    {
        "id": "sliding_window", "name": "Sliding Window", "place": "Window Pass",
        "prereqs": ["two_pointers"], "pos": [17, 4], "building": "gate",
        "lore": "A mountain pass with a moving gate. Push the right edge forward; pull the left edge only when the rule breaks.",
        "tells": ["'contiguous subarray / substring'", "longest / shortest / max under a constraint", "window of size k", "'at most k distinct / replacements'"],
        "spells": [
            {"name": "variable window", "code": "l = 0\nseen = {}\nbest = 0\nfor r, c in enumerate(s):\n    if c in seen and seen[c] >= l:\n        l = seen[c] + 1\n    seen[c] = r\n    best = max(best, r - l + 1)", "note": "Window length is r - l + 1. Off-by-one lives here."},
            {"name": "deque for window max", "code": "from collections import deque\nq = deque()\nq.append(i); q.popleft(); q[0]", "note": "deque pops from both ends in O(1)."},
            {"name": "Counter arithmetic", "code": "need = Counter(t)\nwindow = Counter()\nwindow[c] += 1", "note": "Missing keys read as 0, so += 1 just works."},
        ],
        "ambush": [
            {"s": "Find the length of the longest stretch of a string in which no character repeats.", "tell": "contiguous + longest + constraint"},
            {"s": "Given daily prices, find the best profit from one buy followed later by one sell.", "tell": "track min so far as the left edge"},
        ],
    },
    {
        "id": "binary_search", "name": "Binary Search", "place": "Halving Halls",
        "prereqs": ["two_pointers"], "pos": [17, 11], "building": "temple",
        "lore": "Every door you open cuts the hall in half. Twenty doors search a million rooms.",
        "tells": ["sorted input + O(log n) required", "'minimum X such that...' (search the answer space)", "rotated sorted array", "monotonic yes/no condition"],
        "spells": [
            {"name": "classic template", "code": "l, r = 0, len(nums) - 1\nwhile l <= r:\n    m = (l + r) // 2\n    if nums[m] == target: return m\n    if nums[m] < target: l = m + 1\n    else: r = m - 1\nreturn -1", "note": "// is integer division. Python ints never overflow, so (l+r)//2 is safe."},
            {"name": "search the answer", "code": "l, r = 1, max(piles)\nwhile l < r:\n    k = (l + r) // 2\n    if can_finish(k): r = k\n    else: l = k + 1\nreturn l", "note": "Shape: first value where a monotonic condition flips to True."},
            {"name": "bisect", "code": "import bisect\nbisect.bisect_left(arr, x)\nbisect.bisect_right(arr, x)", "note": "Built-in binary search on sorted lists. Great for timestamps."},
        ],
        "ambush": [
            {"s": "Workers process stacks of crates at a fixed rate per hour. Find the slowest rate that still finishes every stack within H hours.", "tell": "'minimum rate such that' -> binary search the answer"},
            {"s": "A sorted list was rotated at an unknown pivot. Find its smallest element in logarithmic time.", "tell": "rotated sorted + O(log n)"},
        ],
    },
    {
        "id": "linked_list", "name": "Linked List", "place": "Chainlink Docks",
        "prereqs": ["two_pointers"], "pos": [17, 19], "building": "dock",
        "lore": "Boats tied nose to tail. No indices here: you only know the next boat.",
        "tells": ["'linked list' + reverse / merge / reorder", "cycle detection", "'middle node'", "'nth from end'", "O(1) memory in-place"],
        "spells": [
            {"name": "dummy head", "code": "dummy = ListNode(0)\ntail = dummy\n# ... tail.next = node; tail = tail.next\nreturn dummy.next", "note": "Avoids special-casing the first node."},
            {"name": "reverse in place", "code": "prev, cur = None, head\nwhile cur:\n    cur.next, prev, cur = prev, cur, cur.next\nreturn prev", "note": "Tuple assignment evaluates the right side first, so this is safe."},
            {"name": "fast & slow", "code": "slow = fast = head\nwhile fast and fast.next:\n    slow, fast = slow.next, fast.next.next\n    if slow is fast: return True", "note": "Use `is` for identity (same node), not `==`."},
        ],
        "ambush": [
            {"s": "Given the head of a chain of nodes, determine whether following next pointers ever loops back, using constant memory.", "tell": "cycle + O(1) -> fast & slow"},
            {"s": "Remove the k-th node counting from the end of a singly linked chain in one pass.", "tell": "nth from end -> two pointers k apart"},
        ],
    },
    {
        "id": "trees", "name": "Trees", "place": "Elderwood Forest",
        "prereqs": ["binary_search", "linked_list"], "pos": [23, 12], "building": "bigtree",
        "lore": "The heart of the realm. Every branch is a smaller forest. Trust the recursion.",
        "tells": ["'binary tree' / 'BST'", "depth / height / diameter / path", "level by level -> BFS", "validate ordering -> inorder / bounds"],
        "spells": [
            {"name": "recursive DFS", "code": "def depth(node):\n    if not node:\n        return 0\n    return 1 + max(depth(node.left), depth(node.right))", "note": "Base case first. Each call solves its own subtree."},
            {"name": "nonlocal answer", "code": "best = 0\ndef dfs(node):\n    nonlocal best\n    ...\n    best = max(best, left + right)", "note": "nonlocal lets an inner function reassign an outer variable."},
            {"name": "BFS by level", "code": "from collections import deque\nq = deque([root])\nwhile q:\n    for _ in range(len(q)):\n        node = q.popleft()\n        ...", "note": "range(len(q)) freezes the level size before you add children."},
        ],
        "ambush": [
            {"s": "Return the values you would see standing to the right of a binary tree, top to bottom.", "tell": "level by level -> BFS, last of each level"},
            {"s": "Decide whether a binary tree obeys the rule: every left subtree smaller, every right subtree larger.", "tell": "validate BST -> DFS with (low, high) bounds"},
        ],
    },
    {
        "id": "tries", "name": "Tries", "place": "Prefix Peaks",
        "prereqs": ["trees"], "pos": [29, 4], "building": "tower",
        "lore": "A mountain carved letter by letter. Words that share a beginning share a path.",
        "tells": ["'prefix', 'starts with'", "autocomplete", "search many words at once on a board", "wildcard '.' matching"],
        "spells": [
            {"name": "dict-of-dicts trie", "code": "root = {}\nfor w in words:\n    node = root\n    for c in w:\n        node = node.setdefault(c, {})\n    node['$'] = w", "note": "setdefault returns the existing child or inserts a new one."},
            {"name": "class TrieNode", "code": "class TrieNode:\n    def __init__(self):\n        self.children = {}\n        self.end = False", "note": "__init__ runs when you call TrieNode()."},
        ],
        "ambush": [
            {"s": "Build a word store that answers 'is any stored word starting with these letters?' in time proportional to the query length.", "tell": "'starts with' -> trie"},
        ],
    },
    {
        "id": "heap", "name": "Heap / Priority Queue", "place": "Priority Keep",
        "prereqs": ["trees"], "pos": [29, 11], "building": "castle",
        "lore": "The castle always serves the most urgent visitor next, and checking who that is costs nothing.",
        "tells": ["'k largest / smallest / closest / most frequent'", "running median", "repeatedly take the min / max", "merge k sorted things"],
        "spells": [
            {"name": "heapq basics", "code": "import heapq\nh = []\nheapq.heappush(h, x)\nheapq.heappop(h)   # smallest\nh[0]               # peek", "note": "heapq is a MIN-heap only."},
            {"name": "max-heap trick", "code": "heapq.heappush(h, -x)\nlargest = -heapq.heappop(h)", "note": "Negate values to get max-heap behavior."},
            {"name": "size-k heap", "code": "for x in nums:\n    heapq.heappush(h, x)\n    if len(h) > k:\n        heapq.heappop(h)\nreturn h[0]  # kth largest", "note": "O(n log k). Tuples compare element by element: push (priority, item)."},
        ],
        "ambush": [
            {"s": "From a list of points on a plane, return the k that are nearest the origin.", "tell": "'k closest' -> size-k heap"},
            {"s": "Numbers stream in one at a time. After each, report the middle value of everything seen so far.", "tell": "running median -> two heaps"},
        ],
    },
    {
        "id": "backtracking", "name": "Backtracking", "place": "Labyrinth of Choices",
        "prereqs": ["trees"], "pos": [29, 19], "building": "cave",
        "lore": "Every fork is a choice. Walk in, and if it dead-ends, walk back out and undo your footprints.",
        "tells": ["'all combinations / permutations / subsets'", "'generate every valid...'", "place pieces without conflict (N-Queens)", "word path on a grid"],
        "spells": [
            {"name": "choose / explore / undo", "code": "res, path = [], []\ndef bt(i):\n    if i == len(nums):\n        res.append(path[:])\n        return\n    path.append(nums[i]); bt(i + 1)\n    path.pop();           bt(i + 1)", "note": "path[:] copies. Appending `path` itself stores a reference that keeps changing."},
            {"name": "itertools (to check yourself)", "code": "from itertools import permutations, combinations\nlist(permutations([1, 2, 3]))", "note": "Great for verifying answers. Interviewers want the hand-written version."},
        ],
        "ambush": [
            {"s": "Return every possible ordering of a list of distinct numbers.", "tell": "'all permutations' -> backtracking"},
            {"s": "List every way to pick numbers (reuse allowed) from a set that sum exactly to a target.", "tell": "'all combinations' summing to target -> backtracking"},
        ],
    },
    {
        "id": "graphs", "name": "Graphs", "place": "Islandmere",
        "prereqs": ["backtracking"], "pos": [35, 16], "building": "island",
        "lore": "Islands, rivers and ferry routes. Mark where you have been, or you will sail in circles forever.",
        "tells": ["grid of cells + 'islands / regions / connected'", "prerequisites / ordering -> topological sort", "'spread each minute' -> multi-source BFS", "edges list + cycle / components -> union-find"],
        "spells": [
            {"name": "adjacency list", "code": "from collections import defaultdict\nadj = defaultdict(list)\nfor a, b in edges:\n    adj[a].append(b)\n    adj[b].append(a)", "note": "Directed? Only add one direction."},
            {"name": "grid neighbors", "code": "for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):\n    nr, nc = r + dr, c + dc\n    if 0 <= nr < R and 0 <= nc < C:\n        ...", "note": "Python allows chained comparisons: 0 <= x < n."},
            {"name": "union-find", "code": "parent = list(range(n))\ndef find(x):\n    while parent[x] != x:\n        parent[x] = parent[parent[x]]\n        x = parent[x]\n    return x", "note": "Path halving keeps trees flat."},
        ],
        "ambush": [
            {"s": "You must take courses that depend on other courses. Decide whether finishing all of them is possible.", "tell": "prerequisites -> cycle check / topological sort"},
            {"s": "In a grid of fresh and spoiled fruit, spoilage spreads to neighbors each minute. How long until all fruit spoils?", "tell": "'spread each minute' -> multi-source BFS"},
        ],
    },
    {
        "id": "dp1", "name": "1-D Dynamic Programming", "place": "Memory Marsh",
        "prereqs": ["backtracking"], "pos": [35, 23], "building": "hut",
        "lore": "The marsh witch never solves the same riddle twice. She writes every answer in her book.",
        "tells": ["'number of ways'", "'minimum cost / fewest coins / maximum amount'", "choice at each step depends on earlier steps", "can't take adjacent items"],
        "spells": [
            {"name": "@cache", "code": "from functools import cache\n@cache\ndef dp(i):\n    if i >= n: return 0\n    return max(nums[i] + dp(i + 2), dp(i + 1))", "note": "Memoizes for free. Arguments must be hashable."},
            {"name": "bottom-up table", "code": "dp = [float('inf')] * (amount + 1)\ndp[0] = 0\nfor a in range(1, amount + 1):\n    for c in coins:\n        if c <= a:\n            dp[a] = min(dp[a], dp[a - c] + 1)", "note": "float('inf') is a handy 'unreachable' sentinel."},
            {"name": "rolling variables", "code": "a, b = 1, 1\nfor _ in range(n - 1):\n    a, b = b, a + b", "note": "When you only need the last two states, drop the array."},
        ],
        "ambush": [
            {"s": "Coins of fixed values are available in unlimited supply. Find the fewest coins that make an exact amount.", "tell": "'fewest' + choices -> DP (greedy fails)"},
            {"s": "Houses on a street each hold cash; you can't take from two neighbors. Maximize what you take.", "tell": "no adjacent + maximize -> 1-D DP"},
        ],
    },
    {
        "id": "intervals", "name": "Intervals", "place": "Clockwork Plaza",
        "prereqs": ["heap"], "pos": [35, 3], "building": "clock",
        "lore": "The plaza clock never stops scheduling. Sort by start time, and the overlaps line up for you.",
        "tells": ["list of [start, end] pairs", "merge / insert / overlap", "'meeting rooms'", "minimum removals to avoid overlap"],
        "spells": [
            {"name": "sort by key", "code": "intervals.sort(key=lambda iv: iv[0])", "note": "lambda makes a tiny inline function."},
            {"name": "merge loop", "code": "out = [intervals[0]]\nfor s, e in intervals[1:]:\n    if s <= out[-1][1]:\n        out[-1][1] = max(out[-1][1], e)\n    else:\n        out.append([s, e])", "note": "Unpack pairs directly in the for loop."},
        ],
        "ambush": [
            {"s": "Given meeting time ranges, find the fewest rooms needed so no two overlapping meetings share a room.", "tell": "intervals + overlap count -> sort + heap"},
        ],
    },
    {
        "id": "greedy", "name": "Greedy", "place": "Goldrush Gulch",
        "prereqs": ["heap"], "pos": [35, 9], "building": "mine",
        "lore": "Miners grab the best nugget in reach. Sometimes that's wise, and you should be able to prove why.",
        "tells": ["'can you reach the end'", "local best choice never needs undoing", "max subarray sum (Kadane)", "partition into as many parts as possible"],
        "spells": [
            {"name": "Kadane", "code": "cur = best = nums[0]\nfor x in nums[1:]:\n    cur = max(x, cur + x)\n    best = max(best, cur)", "note": "Restart when carrying the past only hurts."},
            {"name": "farthest reach", "code": "reach = 0\nfor i, step in enumerate(nums):\n    if i > reach: return False\n    reach = max(reach, i + step)\nreturn True", "note": "Track one running quantity instead of exploring choices."},
        ],
        "ambush": [
            {"s": "Each array cell says how far you may jump forward from it. Can you reach the last cell from the first?", "tell": "reachability -> greedy farthest reach"},
        ],
    },
    {
        "id": "adv_graphs", "name": "Advanced Graphs", "place": "Dijkstra's Spire",
        "prereqs": ["heap", "graphs"], "pos": [41, 10], "building": "spire",
        "lore": "Weighted roads, toll bridges, the cheapest route. The spire's keepers always expand the closest frontier first.",
        "tells": ["weighted edges + shortest / cheapest", "'minimum cost to connect all' -> MST", "order from alien dictionary -> topo sort", "limited stops -> Bellman-Ford"],
        "spells": [
            {"name": "Dijkstra", "code": "dist = {src: 0}\nh = [(0, src)]\nwhile h:\n    d, u = heapq.heappop(h)\n    if d > dist.get(u, float('inf')): continue\n    for v, w in adj[u]:\n        if d + w < dist.get(v, float('inf')):\n            dist[v] = d + w\n            heapq.heappush(h, (d + w, v))", "note": "Heap of (distance, node). Skip stale entries."},
        ],
        "ambush": [
            {"s": "A signal leaves one server and travels along cables with different delays. How long until every server has it?", "tell": "weighted shortest paths -> Dijkstra"},
        ],
    },
    {
        "id": "dp2", "name": "2-D Dynamic Programming", "place": "Gridlock Ruins",
        "prereqs": ["graphs", "dp1"], "pos": [41, 18], "building": "ruins",
        "lore": "Ancient ruins whose floor is a grid of riddles. Each tile's answer comes from the tiles above and to its left.",
        "tells": ["two strings compared (LCS, edit distance)", "grid paths", "knapsack with a capacity", "state needs two indices"],
        "spells": [
            {"name": "safe 2-D grid", "code": "dp = [[0] * (n + 1) for _ in range(m + 1)]", "note": "NEVER [[0]*(n+1)]*(m+1): every row would be the same list."},
            {"name": "@cache on two args", "code": "@cache\ndef dp(i, j):\n    if i == len(a) or j == len(b): return 0\n    if a[i] == b[j]: return 1 + dp(i + 1, j + 1)\n    return max(dp(i + 1, j), dp(i, j + 1))", "note": "Top-down is often easier to get right first."},
        ],
        "ambush": [
            {"s": "Count the fewest single-character inserts, deletes or swaps that turn one word into another.", "tell": "two strings -> 2-D DP (edit distance)"},
        ],
    },
    {
        "id": "bits", "name": "Bit Manipulation", "place": "Binary Bazaar",
        "prereqs": ["dp1"], "pos": [41, 24], "building": "stall",
        "lore": "Merchants here trade in ones and zeros. XOR cancels pairs; masks reveal secrets.",
        "tells": ["'every element appears twice except one'", "count set bits", "no + or - allowed", "missing number in 0..n"],
        "spells": [
            {"name": "XOR cancel", "code": "res = 0\nfor x in nums:\n    res ^= x", "note": "a ^ a == 0 and a ^ 0 == a."},
            {"name": "bit ops", "code": "n & 1      # lowest bit\nn >> 1     # shift right\nn & (n-1)  # drop lowest set bit\nbin(n).count('1')", "note": "Python ints are unbounded: mask with 0xFFFFFFFF to simulate 32-bit."},
        ],
        "ambush": [
            {"s": "Every number in a list appears exactly twice except one. Find it with constant extra memory.", "tell": "pairs cancel -> XOR"},
        ],
    },
    {
        "id": "math", "name": "Math & Geometry", "place": "Observatory",
        "prereqs": ["graphs", "bits"], "pos": [46, 15], "building": "observatory",
        "lore": "The astronomers rotate star charts in their heads. Matrix tricks, digit tricks, and a little number theory.",
        "tells": ["rotate / spiral a matrix in place", "digit-by-digit arithmetic", "fast power", "cycle in a number sequence"],
        "spells": [
            {"name": "transpose + reverse", "code": "for r in range(n):\n    for c in range(r + 1, n):\n        m[r][c], m[c][r] = m[c][r], m[r][c]\nfor row in m:\n    row.reverse()", "note": "Rotate 90 degrees clockwise in place."},
            {"name": "divmod", "code": "q, digit = divmod(n, 10)", "note": "Quotient and remainder in one call."},
            {"name": "zip(*m)", "code": "list(zip(*matrix))  # transpose (as tuples)", "note": "* unpacks the rows as separate arguments."},
        ],
        "ambush": [
            {"s": "Turn an n x n image a quarter turn clockwise without allocating another matrix.", "tell": "rotate in place -> transpose + reverse"},
        ],
    },
]

# (leetcode number, title, slug, difficulty, pattern id)
_P = [
    # Arrays & Hashing
    (217, "Contains Duplicate", "contains-duplicate", "E", "arrays"),
    (242, "Valid Anagram", "valid-anagram", "E", "arrays"),
    (1, "Two Sum", "two-sum", "E", "arrays"),
    (49, "Group Anagrams", "group-anagrams", "M", "arrays"),
    (347, "Top K Frequent Elements", "top-k-frequent-elements", "M", "arrays"),
    (271, "Encode and Decode Strings", "encode-and-decode-strings", "M", "arrays"),
    (238, "Product of Array Except Self", "product-of-array-except-self", "M", "arrays"),
    (36, "Valid Sudoku", "valid-sudoku", "M", "arrays"),
    (128, "Longest Consecutive Sequence", "longest-consecutive-sequence", "M", "arrays"),
    # Two Pointers
    (125, "Valid Palindrome", "valid-palindrome", "E", "two_pointers"),
    (167, "Two Sum II - Input Array Is Sorted", "two-sum-ii-input-array-is-sorted", "M", "two_pointers"),
    (15, "3Sum", "3sum", "M", "two_pointers"),
    (11, "Container With Most Water", "container-with-most-water", "M", "two_pointers"),
    (42, "Trapping Rain Water", "trapping-rain-water", "H", "two_pointers"),
    # Sliding Window
    (121, "Best Time to Buy and Sell Stock", "best-time-to-buy-and-sell-stock", "E", "sliding_window"),
    (3, "Longest Substring Without Repeating Characters", "longest-substring-without-repeating-characters", "M", "sliding_window"),
    (424, "Longest Repeating Character Replacement", "longest-repeating-character-replacement", "M", "sliding_window"),
    (567, "Permutation in String", "permutation-in-string", "M", "sliding_window"),
    (76, "Minimum Window Substring", "minimum-window-substring", "H", "sliding_window"),
    (239, "Sliding Window Maximum", "sliding-window-maximum", "H", "sliding_window"),
    # Stack
    (20, "Valid Parentheses", "valid-parentheses", "E", "stack"),
    (155, "Min Stack", "min-stack", "M", "stack"),
    (150, "Evaluate Reverse Polish Notation", "evaluate-reverse-polish-notation", "M", "stack"),
    (22, "Generate Parentheses", "generate-parentheses", "M", "stack"),
    (739, "Daily Temperatures", "daily-temperatures", "M", "stack"),
    (853, "Car Fleet", "car-fleet", "M", "stack"),
    (84, "Largest Rectangle in Histogram", "largest-rectangle-in-histogram", "H", "stack"),
    # Binary Search
    (704, "Binary Search", "binary-search", "E", "binary_search"),
    (74, "Search a 2D Matrix", "search-a-2d-matrix", "M", "binary_search"),
    (875, "Koko Eating Bananas", "koko-eating-bananas", "M", "binary_search"),
    (153, "Find Minimum in Rotated Sorted Array", "find-minimum-in-rotated-sorted-array", "M", "binary_search"),
    (33, "Search in Rotated Sorted Array", "search-in-rotated-sorted-array", "M", "binary_search"),
    (981, "Time Based Key-Value Store", "time-based-key-value-store", "M", "binary_search"),
    (4, "Median of Two Sorted Arrays", "median-of-two-sorted-arrays", "H", "binary_search"),
    # Linked List
    (206, "Reverse Linked List", "reverse-linked-list", "E", "linked_list"),
    (21, "Merge Two Sorted Lists", "merge-two-sorted-lists", "E", "linked_list"),
    (141, "Linked List Cycle", "linked-list-cycle", "E", "linked_list"),
    (143, "Reorder List", "reorder-list", "M", "linked_list"),
    (19, "Remove Nth Node From End of List", "remove-nth-node-from-end-of-list", "M", "linked_list"),
    (138, "Copy List with Random Pointer", "copy-list-with-random-pointer", "M", "linked_list"),
    (2, "Add Two Numbers", "add-two-numbers", "M", "linked_list"),
    (287, "Find the Duplicate Number", "find-the-duplicate-number", "M", "linked_list"),
    (146, "LRU Cache", "lru-cache", "M", "linked_list"),
    (23, "Merge k Sorted Lists", "merge-k-sorted-lists", "H", "linked_list"),
    (25, "Reverse Nodes in k-Group", "reverse-nodes-in-k-group", "H", "linked_list"),
    # Trees
    (226, "Invert Binary Tree", "invert-binary-tree", "E", "trees"),
    (104, "Maximum Depth of Binary Tree", "maximum-depth-of-binary-tree", "E", "trees"),
    (543, "Diameter of Binary Tree", "diameter-of-binary-tree", "E", "trees"),
    (110, "Balanced Binary Tree", "balanced-binary-tree", "E", "trees"),
    (100, "Same Tree", "same-tree", "E", "trees"),
    (572, "Subtree of Another Tree", "subtree-of-another-tree", "E", "trees"),
    (235, "Lowest Common Ancestor of a Binary Search Tree", "lowest-common-ancestor-of-a-binary-search-tree", "M", "trees"),
    (102, "Binary Tree Level Order Traversal", "binary-tree-level-order-traversal", "M", "trees"),
    (199, "Binary Tree Right Side View", "binary-tree-right-side-view", "M", "trees"),
    (1448, "Count Good Nodes in Binary Tree", "count-good-nodes-in-binary-tree", "M", "trees"),
    (98, "Validate Binary Search Tree", "validate-binary-search-tree", "M", "trees"),
    (230, "Kth Smallest Element in a BST", "kth-smallest-element-in-a-bst", "M", "trees"),
    (105, "Construct Binary Tree from Preorder and Inorder Traversal", "construct-binary-tree-from-preorder-and-inorder-traversal", "M", "trees"),
    (124, "Binary Tree Maximum Path Sum", "binary-tree-maximum-path-sum", "H", "trees"),
    (297, "Serialize and Deserialize Binary Tree", "serialize-and-deserialize-binary-tree", "H", "trees"),
    # Tries
    (208, "Implement Trie (Prefix Tree)", "implement-trie-prefix-tree", "M", "tries"),
    (211, "Design Add and Search Words Data Structure", "design-add-and-search-words-data-structure", "M", "tries"),
    (212, "Word Search II", "word-search-ii", "H", "tries"),
    # Heap
    (703, "Kth Largest Element in a Stream", "kth-largest-element-in-a-stream", "E", "heap"),
    (1046, "Last Stone Weight", "last-stone-weight", "E", "heap"),
    (973, "K Closest Points to Origin", "k-closest-points-to-origin", "M", "heap"),
    (215, "Kth Largest Element in an Array", "kth-largest-element-in-an-array", "M", "heap"),
    (621, "Task Scheduler", "task-scheduler", "M", "heap"),
    (355, "Design Twitter", "design-twitter", "M", "heap"),
    (295, "Find Median from Data Stream", "find-median-from-data-stream", "H", "heap"),
    # Backtracking
    (78, "Subsets", "subsets", "M", "backtracking"),
    (39, "Combination Sum", "combination-sum", "M", "backtracking"),
    (40, "Combination Sum II", "combination-sum-ii", "M", "backtracking"),
    (46, "Permutations", "permutations", "M", "backtracking"),
    (90, "Subsets II", "subsets-ii", "M", "backtracking"),
    (79, "Word Search", "word-search", "M", "backtracking"),
    (131, "Palindrome Partitioning", "palindrome-partitioning", "M", "backtracking"),
    (17, "Letter Combinations of a Phone Number", "letter-combinations-of-a-phone-number", "M", "backtracking"),
    (51, "N-Queens", "n-queens", "H", "backtracking"),
    # Graphs
    (200, "Number of Islands", "number-of-islands", "M", "graphs"),
    (695, "Max Area of Island", "max-area-of-island", "M", "graphs"),
    (133, "Clone Graph", "clone-graph", "M", "graphs"),
    (286, "Walls and Gates", "walls-and-gates", "M", "graphs"),
    (994, "Rotting Oranges", "rotting-oranges", "M", "graphs"),
    (417, "Pacific Atlantic Water Flow", "pacific-atlantic-water-flow", "M", "graphs"),
    (130, "Surrounded Regions", "surrounded-regions", "M", "graphs"),
    (207, "Course Schedule", "course-schedule", "M", "graphs"),
    (210, "Course Schedule II", "course-schedule-ii", "M", "graphs"),
    (261, "Graph Valid Tree", "graph-valid-tree", "M", "graphs"),
    (323, "Number of Connected Components in an Undirected Graph", "number-of-connected-components-in-an-undirected-graph", "M", "graphs"),
    (684, "Redundant Connection", "redundant-connection", "M", "graphs"),
    (127, "Word Ladder", "word-ladder", "H", "graphs"),
    # Advanced Graphs
    (743, "Network Delay Time", "network-delay-time", "M", "adv_graphs"),
    (332, "Reconstruct Itinerary", "reconstruct-itinerary", "H", "adv_graphs"),
    (1584, "Min Cost to Connect All Points", "min-cost-to-connect-all-points", "M", "adv_graphs"),
    (778, "Swim in Rising Water", "swim-in-rising-water", "H", "adv_graphs"),
    (269, "Alien Dictionary", "alien-dictionary", "H", "adv_graphs"),
    (787, "Cheapest Flights Within K Stops", "cheapest-flights-within-k-stops", "M", "adv_graphs"),
    # 1-D DP
    (70, "Climbing Stairs", "climbing-stairs", "E", "dp1"),
    (746, "Min Cost Climbing Stairs", "min-cost-climbing-stairs", "E", "dp1"),
    (198, "House Robber", "house-robber", "M", "dp1"),
    (213, "House Robber II", "house-robber-ii", "M", "dp1"),
    (5, "Longest Palindromic Substring", "longest-palindromic-substring", "M", "dp1"),
    (647, "Palindromic Substrings", "palindromic-substrings", "M", "dp1"),
    (91, "Decode Ways", "decode-ways", "M", "dp1"),
    (322, "Coin Change", "coin-change", "M", "dp1"),
    (152, "Maximum Product Subarray", "maximum-product-subarray", "M", "dp1"),
    (139, "Word Break", "word-break", "M", "dp1"),
    (300, "Longest Increasing Subsequence", "longest-increasing-subsequence", "M", "dp1"),
    (416, "Partition Equal Subset Sum", "partition-equal-subset-sum", "M", "dp1"),
    # 2-D DP
    (62, "Unique Paths", "unique-paths", "M", "dp2"),
    (1143, "Longest Common Subsequence", "longest-common-subsequence", "M", "dp2"),
    (309, "Best Time to Buy and Sell Stock with Cooldown", "best-time-to-buy-and-sell-stock-with-cooldown", "M", "dp2"),
    (518, "Coin Change II", "coin-change-ii", "M", "dp2"),
    (494, "Target Sum", "target-sum", "M", "dp2"),
    (97, "Interleaving String", "interleaving-string", "M", "dp2"),
    (329, "Longest Increasing Path in a Matrix", "longest-increasing-path-in-a-matrix", "H", "dp2"),
    (115, "Distinct Subsequences", "distinct-subsequences", "H", "dp2"),
    (72, "Edit Distance", "edit-distance", "M", "dp2"),
    (312, "Burst Balloons", "burst-balloons", "H", "dp2"),
    (10, "Regular Expression Matching", "regular-expression-matching", "H", "dp2"),
    # Greedy
    (53, "Maximum Subarray", "maximum-subarray", "M", "greedy"),
    (55, "Jump Game", "jump-game", "M", "greedy"),
    (45, "Jump Game II", "jump-game-ii", "M", "greedy"),
    (134, "Gas Station", "gas-station", "M", "greedy"),
    (846, "Hand of Straights", "hand-of-straights", "M", "greedy"),
    (1899, "Merge Triplets to Form Target Triplet", "merge-triplets-to-form-target-triplet", "M", "greedy"),
    (763, "Partition Labels", "partition-labels", "M", "greedy"),
    (678, "Valid Parenthesis String", "valid-parenthesis-string", "M", "greedy"),
    # Intervals
    (57, "Insert Interval", "insert-interval", "M", "intervals"),
    (56, "Merge Intervals", "merge-intervals", "M", "intervals"),
    (435, "Non-overlapping Intervals", "non-overlapping-intervals", "M", "intervals"),
    (252, "Meeting Rooms", "meeting-rooms", "E", "intervals"),
    (253, "Meeting Rooms II", "meeting-rooms-ii", "M", "intervals"),
    (1851, "Minimum Interval to Include Each Query", "minimum-interval-to-include-each-query", "H", "intervals"),
    # Math & Geometry
    (48, "Rotate Image", "rotate-image", "M", "math"),
    (54, "Spiral Matrix", "spiral-matrix", "M", "math"),
    (73, "Set Matrix Zeroes", "set-matrix-zeroes", "M", "math"),
    (202, "Happy Number", "happy-number", "E", "math"),
    (66, "Plus One", "plus-one", "E", "math"),
    (50, "Pow(x, n)", "powx-n", "M", "math"),
    (43, "Multiply Strings", "multiply-strings", "M", "math"),
    (2013, "Detect Squares", "detect-squares", "M", "math"),
    # Bit Manipulation
    (136, "Single Number", "single-number", "E", "bits"),
    (191, "Number of 1 Bits", "number-of-1-bits", "E", "bits"),
    (338, "Counting Bits", "counting-bits", "E", "bits"),
    (190, "Reverse Bits", "reverse-bits", "E", "bits"),
    (268, "Missing Number", "missing-number", "E", "bits"),
    (371, "Sum of Two Integers", "sum-of-two-integers", "M", "bits"),
    (7, "Reverse Integer", "reverse-integer", "M", "bits"),
]

# Problems that are LeetCode Premium; neetcode.io hosts free versions (search the title).
PREMIUM = {271, 286, 252, 253, 261, 323, 269}

PROBLEMS = [
    {
        "id": n, "title": t, "slug": s, "diff": d, "pattern": p,
        "url": f"https://leetcode.com/problems/{s}/",
        "premium": n in PREMIUM,
    }
    for (n, t, s, d, p) in _P
]

PATTERN_BY_ID = {p["id"]: p for p in PATTERNS}
PROBLEM_BY_ID = {p["id"]: p for p in PROBLEMS}
