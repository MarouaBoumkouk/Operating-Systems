#include "kernel/types.h"
#include "user/user.h"

int main(void){
int pid;

for(int i = 0; i < 5; i++){
    getpid();
}

printf("parent getpid count before using fork: %d\n", getcount(11));

pid = fork();

if(pid < 0){

printf("fork failed\n");
exit(1);

}

if(pid == 0){

printf("child getpid count after fork: %d\n", getcount(11));

for(int i = 0; i < 3; i++){
getpid();

}


printf("child getpid count after 3 calls: %d\n", getcount(11));
exit(0);
}

wait(0);


printf("parent getpid count after child: %d\n", getcount(11));
exit(0);
}
