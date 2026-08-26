/**
 * Definition for singly-linked list.
 * public class ListNode {
 *     int val;
 *     ListNode next;
 *     ListNode() {}
 *     ListNode(int val) { this.val = val; }
 *     ListNode(int val, ListNode next) { this.val = val; this.next = next; }
 * }
 */
class Solution {
    public boolean isPalindrome(ListNode head) {
        if(head==null||head.next==null){
            return true;
        }
        ListNode node=head;
        ListNode node1=head;
        ListNode prev=null;
        int flag=0;

        while (node1 != null && node1.next != null) {
            node1 = node1.next.next;
            ListNode curr = node.next;
            node.next = prev;
            prev = node;
            node = curr;

            
        }
        while(node!=null&&prev!=null){
            if(node1!=null){
                node=node.next;
                node1=node1.next;
            }
           
            if(prev.val!=node.val){
                return false;
            }
            prev=prev.next;
            node=node.next;
        }
        return true;
    }
}
