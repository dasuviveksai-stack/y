class Solution {
    public boolean check(int[] nums) {
        int flag=nums.length;
        for(int i=0;i<nums.length-1;i++){
            if(nums[i]>nums[i+1]){
                flag=i+1;
                break;

            }
            
            
          
        }
        for(int i=flag;i<nums.length-1;i++){
            if(nums[i]>nums[i+1]){
                return false;
            }
            
        }
        if(flag != nums.length && nums[nums.length-1] > nums[0]){
            return false;
        }
        return true;
    }
}
