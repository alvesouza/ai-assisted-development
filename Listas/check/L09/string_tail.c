/* L09 Q2: PP Exercise 32. string_tail as printed (strcpy on overlapping buffers: undefined
 * behaviour) and the fix with memmove, which is defined for overlapping regions.
 * Build: gcc -std=c11 -Wall -Wextra -O2 string_tail.c -o string_tail && ./string_tail */
#include <stdio.h>
#include <string.h>

/* Truncate string to its last maxlen chars (book version; UB when it copies) */
void string_tail(char *string, int maxlen) {
    int len = strlen(string);
    if (len > maxlen) {
        strcpy(string, string + (len - maxlen));
    }
}

/* Fixed: memmove handles overlap; size_t avoids int truncation; maxlen < 0 is rejected. */
void string_tail_fixed(char *s, size_t maxlen) {
    size_t len = strlen(s);
    if (len > maxlen)
        memmove(s, s + (len - maxlen), maxlen + 1);   /* +1 copies the terminating NUL */
}

int main(void) {
    const char *cases[] = {"abcdefghij", "short", "", "0123456789abcdefghijklmnopqrstuvwxyz"};
    size_t keep[] = {3, 10, 2, 7};
    int bad = 0;
    for (int i = 0; i < 4; i++) {
        char a[64], b[64], want[64];
        strcpy(a, cases[i]); strcpy(b, cases[i]);
        size_t len = strlen(cases[i]);
        strcpy(want, len > keep[i] ? cases[i] + (len - keep[i]) : cases[i]);
        string_tail(a, (int)keep[i]);
        string_tail_fixed(b, keep[i]);
        printf("%-38s keep=%-2zu book=\"%s\" fixed=\"%s\"\n", cases[i], keep[i], a, b);
        if (strcmp(b, want) != 0) bad++;
    }
    printf("fixed version: %s\n", bad ? "MISMATCH" : "all cases correct");
    return bad;
}
