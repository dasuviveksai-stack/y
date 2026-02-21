class Solution {
    public int longestOnes(int[] nums, int k) {
           // Please write your return statement here
         int i=0;
        int j=0;
        int kc=0;
        int max=0;
        while(i<nums.length){
          if(nums[i]==0)
          kc++;
        
        while(kc>k){
            if(nums[j]==0)
            kc--;
            j++;
        }
        
        max=Math.max(max,i-j+1);
        i++;
        }
        return max;
    }
    
}
