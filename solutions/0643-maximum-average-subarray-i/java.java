class Solution {
    public double findMaxAverage(int[] nums, int k) {
        int i=0,j=0;
        double winavg=0;
        double winsum=0;
        double max=Double.NEGATIVE_INFINITY;
        while(j<nums.length){
           winsum+=nums[j];
           
           if(j-i+1==k){
          winavg=winsum/k; 
         
           max=Math.max(max,winavg);
            winsum=winsum-nums[i++];
            }j++;


        }
        return max;

    }
}
