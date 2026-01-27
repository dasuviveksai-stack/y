class Solution {
    public boolean containsDuplicate(int[] nums) {
        Arrays.sort(nums);
        boolean k=false;
        for(int i=0;i<nums.length-1;i++){
            if(nums[i]==nums[i+1])
            k=true;

        }
        return k;
    }
}
