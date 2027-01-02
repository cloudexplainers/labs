/* A tiny notes app for two people, with one very ordinary bug.
   gcc -Wall -Wextra -O2 notes.c -o notes && ./notes 8080 */
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

typedef struct Note { int id, owner; time_t saved; char text[80]; } Note;

Note *notes[50];
Note *pin;                       /* your pinned note: a key to its room */
int next_id = 1;

void save(int owner, const char *text) {
    for (int i = 0; i < 50; i++) if (!notes[i]) {
        Note *n = malloc(sizeof(Note));
        n->id = next_id++; n->owner = owner; n->saved = time(NULL);
        snprintf(n->text, sizeof n->text, "%s", text);
        notes[i] = n;
        printf("save    \"%s\" -> room %p\n", n->text, (void *)n); fflush(stdout);
        return;
    }
}

void delete(int id) {
    for (int i = 0; i < 50; i++) if (notes[i] && notes[i]->id == id) {
        printf("delete  \"%s\" -> room %p is free\n", notes[i]->text, (void *)notes[i]); fflush(stdout);
        free(notes[i]);          /* and nobody told `pin` */
        notes[i] = NULL;
    }
}

void pin_note(int id) {
    for (int i = 0; i < 50; i++) if (notes[i] && notes[i]->id == id) {
        pin = notes[i];
        printf("pin     \"%s\" -> key to room %p\n", pin->text, (void *)pin); fflush(stdout);
    }
}

static char out[65536], page[16384], req[8192];

void escape(char *to, const char *from) {
    for (; *from; from++) { if (*from == '"' || *from == '\\') *to++ = '\\'; *to++ = *from; }
    *to = 0;
}

void state(int who) {
    char safe[200], *p = out;
    escape(safe, who == 1 && pin ? pin->text : "");
    p += sprintf(p, "{\"pin\":\"%s\",\"notes\":[", safe);
    for (int i = 0, first = 1; i < 50; i++) if (notes[i] && notes[i]->owner == who) {
        escape(safe, notes[i]->text);
        p += sprintf(p, "%s{\"id\":%d,\"text\":\"%s\"}", first ? "" : ",", notes[i]->id, safe); first = 0;
    }
    sprintf(p, "]}");
}

int main(int argc, char **argv) {
    const char *names[] = {"page.html", "two.html"}; (void)argc;
    int s = socket(AF_INET, SOCK_STREAM, 0), one = 1;
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(atoi(argv[1])), .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    setsockopt(s, SOL_SOCKET, SO_REUSEADDR, &one, sizeof one);
    if (bind(s, (struct sockaddr *)&a, sizeof a) || listen(s, 16)) return perror("listen"), 1;
    for (;;) {
        int c = accept(s, NULL, NULL);
        ssize_t n = read(c, req, sizeof req - 1);
        if (n <= 0) { close(c); continue; }
        req[n] = 0;
        char *body = strstr(req, "\r\n\r\n"), method[8] = "", path[64] = "";
        sscanf(req, "%7s %63s", method, path);
        const char *type = "application/json";
        strcpy(out, "{}");
        if (!strncmp(path, "/save/", 6) && body) save(atoi(path + 6), body + 4);
        else if (!strncmp(path, "/delete/", 8)) delete(atoi(path + 8));
        else if (!strncmp(path, "/pin/", 5)) pin_note(atoi(path + 5));
        else if (!strncmp(path, "/state/", 7)) state(atoi(path + 7));
        else {
            static FILE *f; f = fopen(names[!strcmp(path, "/")], "r");
            size_t k = f ? fread(page, 1, sizeof page - 1, f) : 0; page[k] = 0; if (f) fclose(f);
            strcpy(out, page); type = "text/html";
        }
        dprintf(c, "HTTP/1.1 200 OK\r\nContent-Type: %s\r\nContent-Length: %zu\r\nConnection: close\r\n\r\n%s", type, strlen(out), out);
        close(c);
    }
}
