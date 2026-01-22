class Solution {
    public int strStr(String haystack, String needle) {
        int n=haystack.length();
        int m=needle.length();
        int b=-1;
        int x=0;
        for(int i=0;i<n;i++){
           if(needle.charAt(0)==haystack.charAt(i)){
            if(i+m<n+1){
                int flag=0;
                for(int j=0;j<m;j++){
                    if(haystack.charAt(i+j)!=needle.charAt(j)){
                        flag++;

                    }
                    if(j==m-1&&flag==0){
                        b=i;
                        x++;
                        break;
                    }


                }
                
            }
           } 
           if(x!=0)
           break;
        }


       return b; 
    }
}
