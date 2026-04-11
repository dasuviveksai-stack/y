class Solution {
    public int countDigitOccurrences(int[] nums, int digit) {
        int l=0;
        for(int i=0;i<nums.length;i++){
            while(nums[i]!=0){
                int k=nums[i]%10;
                if(k==digit){
                    l++;
                }
                nums[i]=nums[i]/10;
            }
        }
        return l;
    }
}
