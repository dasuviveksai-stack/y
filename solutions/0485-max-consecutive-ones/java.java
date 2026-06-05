class Solution {
    public int findMaxConsecutiveOnes(int[] nums) {
        int count1=0;
        int count=0;
        for(int i=0;i<nums.length;i++){
          
          if(nums[i]==0){
           count1=Math.max(count1,count);
            count=0;
          }
          if(nums[i]==1)
          count++;
          if(i==nums.length-1){
            count1=Math.max(count1,count);
          }
        }
        return count1;
    }
}
