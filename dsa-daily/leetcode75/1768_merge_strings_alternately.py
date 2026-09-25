"""
LeetCode 1768 - Merge Strings Alternately (Easy)
https://leetcode.com/problems/merge-strings-alternately/

Merge two strings by alternating letters, starting with word1.
Leftover letters from the longer string are appended at the end.

Approach: walk both strings with a single index up to the longer length,
appending word1[i] and word2[i] when each is in range.
Time: O(n + m)   Space: O(n + m)
"""


class Solution(object):
    def mergeAlternately(self, word1, word2):
        result = []
        for i in range(max(len(word1), len(word2))):
            if i < len(word1):
                result.append(word1[i])
            if i < len(word2):
                result.append(word2[i])
        return "".join(result)


if __name__ == "__main__":
    s = Solution()
    assert s.mergeAlternately("abc", "pqr") == "apbqcr"
    assert s.mergeAlternately("ab", "pqrs") == "apbqrs"
    assert s.mergeAlternately("abcd", "pq") == "apbqcd"
    print("All tests passed")
