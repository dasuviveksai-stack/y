class Solution {
    public int search(int[] nums, int target) {
      int n=0;
      for(int i=0;i<nums.length;i++){
        if(nums[i]==target){
        n=i;
        break;}
        n=-1;
      }
      
      return n;

    }
}
