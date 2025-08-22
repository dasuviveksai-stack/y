class Solution {
    public int[] countBits(int n) {
    int[] i=new int[n+1];

     
     
      for(int t=0;t<=n;t=t+2){  
        
        int count=0;
        int k=t;
        if(k%2!=0){
            count++;
            k--;}
       while( k!=0){
        if(k%2!=0)
        count++;
        k=k/2;
       }
       i[t]=count;
       if(t<n)
       i[t+1]=count+1;

      }
     return i;

    }
}
