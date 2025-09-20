class Solution {
    public int[] plusOne(int[] digits) {
      int r=digits.length;
      int m=r;
      int n=0;
      
      if(digits[r-1]!=9){
      digits[r-1]++;
      return digits;
      }

    //   else{
    //   for(int i=0;i<r;i++){
    //     n=n*10+digits[i];
    //   }
    //   int m=n;
    //   n++;
      
    //  while(m!=0){
    //     m=m/10;
    //     n=n/10;

    //  }
    //  if(m!=n){
    //     r++;

    //  }

    //    int arr[]=new int[r] ;
    //    for(int i=r-1;i>=0;i--){
    //     arr[i]=r%10;
    //     r=r/10;
    //    }
    //    return arr;}
    else{
        while(digits[r-1]==9){
            digits[r-1]=0;
            if(r-2<0){
             int arr[]=new int[m+1];  
             arr[0]=1;
             
            System.out.print("a") ;
             return arr;
            }
           else if(digits[r-2]!=9){
            digits[r-2]++;
            return digits;
           }
            r--;
        }
    }
    return digits;
    }

}
