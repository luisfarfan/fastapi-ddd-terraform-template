"""Items endpoints - Example CRUD operations."""

from fastapi import APIRouter, HTTPException, status

from luppa.api.schemas.item import Item, ItemCreate, ItemUpdate

router = APIRouter()

# In-memory storage (replace with database in production)
items_db: dict[int, Item] = {}
next_id = 1


@router.post("/items", response_model=Item, status_code=status.HTTP_201_CREATED)
async def create_item(item: ItemCreate) -> Item:
    """Create a new item.
    
    Args:
        item: Item data to create.
        
    Returns:
        The created item.
    """
    global next_id
    new_item = Item(id=next_id, **item.model_dump())
    items_db[next_id] = new_item
    next_id += 1
    return new_item


@router.get("/items", response_model=list[Item])
async def list_items(skip: int = 0, limit: int = 100) -> list[Item]:
    """List all items with pagination.
    
    Args:
        skip: Number of items to skip.
        limit: Maximum number of items to return.
        
    Returns:
        List of items.
    """
    items = list(items_db.values())
    return items[skip : skip + limit]


@router.get("/items/{item_id}", response_model=Item)
async def get_item(item_id: int) -> Item:
    """Get a specific item by ID.
    
    Args:
        item_id: The ID of the item to retrieve.
        
    Returns:
        The requested item.
        
    Raises:
        HTTPException: If item not found.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found",
        )
    return items_db[item_id]


@router.put("/items/{item_id}", response_model=Item)
async def update_item(item_id: int, item: ItemUpdate) -> Item:
    """Update an existing item.
    
    Args:
        item_id: The ID of the item to update.
        item: Updated item data.
        
    Returns:
        The updated item.
        
    Raises:
        HTTPException: If item not found.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found",
        )
    
    stored_item = items_db[item_id]
    update_data = item.model_dump(exclude_unset=True)
    updated_item = stored_item.model_copy(update=update_data)
    items_db[item_id] = updated_item
    return updated_item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int) -> None:
    """Delete an item.
    
    Args:
        item_id: The ID of the item to delete.
        
    Raises:
        HTTPException: If item not found.
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found",
        )
    del items_db[item_id]

