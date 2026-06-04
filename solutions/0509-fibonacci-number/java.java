class Solution {
    public int fib(int n) {
    
        int a=0,b=1;
        for(int i=0;i<n-1;i++){
            int temp=b;
            b+=a;
            a=temp;       }
            if(n==0)
            return a;
            return b;
    }
}
