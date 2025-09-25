# Batch migration script for processing multiple Assembla tickets
# Usage: python batch_migrate.py --config config.ini --ticket-list tickets.txt

import argparse
import logging
import time
from assembla_to_ado_migration import MigrationManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('batch_migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def read_ticket_list(file_path: str) -> list:
    """Read ticket IDs from a text file (one per line)"""
    try:
        with open(file_path, 'r') as f:
            tickets = [line.strip() for line in f.readlines() if line.strip()]
        return tickets
    except FileNotFoundError:
        logger.error(f"Ticket list file not found: {file_path}")
        return []


def main():
    parser = argparse.ArgumentParser(description='Batch migrate Assembla tickets to Azure DevOps')
    parser.add_argument('--config', required=True, help='Path to configuration file')
    parser.add_argument('--ticket-list', required=True, help='Path to file containing ticket IDs (one per line)')
    parser.add_argument('--ado-work-item-id', type=int, help='Specific ADO work item ID to post ALL revisions to')
    parser.add_argument('--dry-run', action='store_true', help='Run without making changes to ADO')
    parser.add_argument('--delay', type=float, default=2.0, help='Delay between tickets (seconds)')
    
    args = parser.parse_args()
    
    # Read ticket list
    tickets = read_ticket_list(args.ticket_list)
    if not tickets:
        logger.error("No tickets found to process")
        return 1
    
    logger.info(f"Found {len(tickets)} tickets to process")
    
    # Initialize migration manager
    migration_manager = MigrationManager(args.config)
    
    # Process each ticket
    successful = 0
    failed = 0
    
    for i, ticket_id in enumerate(tickets, 1):
        logger.info(f"Processing ticket {i}/{len(tickets)}: {ticket_id}")
        
        try:
            if args.dry_run:
                # In dry run, just fetch and display the data
                revisions = migration_manager.assembla_api.get_ticket_revisions(ticket_id)
                logger.info(f"[DRY RUN] Would migrate {len(revisions)} revisions for ticket {ticket_id}")
                if args.ado_work_item_id:
                    logger.info(f"[DRY RUN] Would post to ADO work item: {args.ado_work_item_id}")
                successful += 1
            else:
                # Perform actual migration
                if migration_manager.migrate_ticket_revisions(ticket_id, args.ado_work_item_id):
                    successful += 1
                    logger.info(f"Successfully migrated ticket {ticket_id}")
                else:
                    failed += 1
                    logger.error(f"Failed to migrate ticket {ticket_id}")
            
            # Add delay between tickets to avoid rate limiting
            if i < len(tickets):  # Don't delay after the last ticket
                time.sleep(args.delay)
                
        except KeyboardInterrupt:
            logger.info("Batch migration interrupted by user")
            break
        except Exception as e:
            failed += 1
            logger.error(f"Unexpected error processing ticket {ticket_id}: {e}")
    
    # Summary
    total = successful + failed
    logger.info(f"Batch migration completed: {successful}/{total} tickets processed successfully")
    
    if failed > 0:
        logger.warning(f"{failed} tickets failed to migrate")
        return 1
    else:
        logger.info("All tickets migrated successfully")
        return 0


if __name__ == "__main__":
    exit(main())