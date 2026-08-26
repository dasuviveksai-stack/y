/**
 * Definition for singly-linked list.
 * class ListNode {
 *     int val;
 *     ListNode next;
 *     ListNode(int x) {
 *         val = x;
 *         next = null;
 *     }
 * }
 */
public class Solution {
    public boolean hasCycle(ListNode head) {
       
        ListNode node=head;
        ListNode node1=head;
        if(head==null)
        return false;
        while(node.next!=null&&node1.next!=null&&node1.next.next!=null){
            node=node.next;
            node1=node1.next.next;
            if(node==node1)
            return true;

        }
        
            return false;
        
    }
    }
