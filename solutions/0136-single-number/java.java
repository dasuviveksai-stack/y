class Solution {
    public int singleNumber(int[] nums) {
        int ans=0;
        int len=nums.length;
        for(int t=0;t<len;t++){
            ans=ans^nums[t];
        }return ans;
    }
}
