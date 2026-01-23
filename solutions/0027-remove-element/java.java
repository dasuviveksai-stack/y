class Solution {
    public int removeElement(int[] nums, int val) {
        int k=0;
        for(int i=0;i<nums.length;i++){
            if(nums[i]!=val)
            k++;
            
        }
        int j=0;
        for(int i=0;i<nums.length;i++ ){
            if(nums[i]!=val){
                nums[j++]=nums[i];
            }
        }
        return k;
    }
}
