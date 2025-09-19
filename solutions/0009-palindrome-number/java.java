class Solution {
    public boolean isPalindrome(int x) {
        int n=0;
        int c=x;
        if(c<0)
        return false;
        
            while(x!=0){
             n=n*10;
             n+=x%10;
             x=x/10;
            }
            System.out.print(n);
                  
        if(n==c)
        return true;
        else 
        return false;
        
       
    }
}
