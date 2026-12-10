#include <stdio.h>
#include <string.h>
#define MAXR 64
#define MAXC 256
typedef struct { int H, W; char grid[MAXR][MAXC]; } Region;
static Region regions[16]; static int nregions=0;
int main(int argc,char**argv){
    FILE*f=fopen(argv[1],"rb"); char line[MAXC+8]; Region*cur=NULL; int pendingspace=1;
    while(fgets(line,sizeof line,f)){
        int len=strlen(line);
        while(len&&(line[len-1]=='\n'||line[len-1]=='\r'))line[--len]=0;
        if(len==0){pendingspace=1;continue;}
        if(pendingspace){cur=&regions[nregions++];cur->H=0;pendingspace=0;}
        strcpy(cur->grid[cur->H++],line);
    }
    printf("nregions=%d\n",nregions);
    for(int i=0;i<nregions;i++){int nr=0,ns=0;
        for(int r=0;r<regions[i].H;r++){for(int c=0;c<(int)strlen(regions[i].grid[r]);c++){if(regions[i].grid[r][c]=='@')nr++;if(regions[i].grid[r][c]=='S')ns++;}}
        printf("reg %d H=%d W=%d rob=%d sh=%d\n",i,regions[i].H,(int)strlen(regions[i].grid[0]),nr,ns);}
    return 0;
}
