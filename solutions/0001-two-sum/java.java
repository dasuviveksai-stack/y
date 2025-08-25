class Solution {
    public int[] twoSum(int[] nums, int target) {
    int[] a=new int[2];
     int len=nums.length;
     int sum;
    
     for (int i=0;i<len;i++){
        for (int j=i+1;j<len;j++){
            sum=nums[j]+nums[i];
            if(sum==target){
                a[0]=i;
                a[1]=j;
                i=len;
                break;
                
            }
        }
     }
     return a;
    
        
    }
}
