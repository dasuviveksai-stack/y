class Solution {
    public int minSubArrayLen(int target, int[] nums) {
        int i=0;
        int j=0;
        int ml=nums.length;
        int l=nums.length;
        int sum=0;
        int sum1=0;
        while(j<nums.length){
            sum+=nums[j];
            sum1+=nums[j];
            while(sum>=target){
                l=j-i+1;
                sum-=nums[i++];
            }
            ml=Math.min(l,ml);
            j++;
        }
        if(sum1<target){
            ml=0;
        }
       
        return ml;
    }
}
